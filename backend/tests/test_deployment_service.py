import json
import subprocess
import unittest
from io import StringIO
from unittest.mock import MagicMock, patch

from infrastructure.deployment import DeploymentService
from shared import (
    BuildResult,
    DeploymentError,
    DeploymentImageError,
    DeploymentResourceError,
    DeploymentResult,
    DeploymentTimeoutError,
    Instance,
)

RUN = "infrastructure.deployment.service.subprocess.run"
POPEN = "infrastructure.deployment.service.subprocess.Popen"
CONNECT = "infrastructure.deployment.service.socket.create_connection"


def _ok() -> subprocess.CompletedProcess:
    return subprocess.CompletedProcess([], 0, "", "")


def _instance() -> Instance:
    return Instance(
        id="abc123456789",
        name="demo",
        repository_url="https://github.com/user/demo",
        port=8000,
        environment_id="env",
    )


def _image(image: str = "poc:1") -> BuildResult:
    return BuildResult(image=image)


class DeploymentServiceApplyTest(unittest.TestCase):
    def test_empty_image_raises_deployment_image_error(self) -> None:
        with self.assertRaises(DeploymentImageError) as ctx:
            DeploymentService().apply(_instance(), _image("   "))

        self.assertIsInstance(ctx.exception, DeploymentError)

    def test_image_load_failure_raises_deployment_image_error(self) -> None:
        with patch(
            RUN,
            return_value=subprocess.CompletedProcess([], 1, "", "image not found"),
        ):
            with self.assertRaises(DeploymentImageError):
                DeploymentService().apply(_instance(), _image())

    def test_missing_binary_raises_deployment_resource_error(self) -> None:
        with patch(RUN, side_effect=FileNotFoundError("minikube")):
            with self.assertRaises(DeploymentResourceError) as ctx:
                DeploymentService().apply(_instance(), _image())

        self.assertIsInstance(ctx.exception, DeploymentError)

    def test_apply_failure_raises_deployment_resource_error(self) -> None:
        with patch(
            RUN,
            side_effect=[
                _ok(),
                subprocess.CompletedProcess([], 1, "", "invalid manifest"),
            ],
        ):
            with self.assertRaises(DeploymentResourceError):
                DeploymentService().apply(_instance(), _image())

    def test_deployment_waits_for_the_app_port_before_being_ready(self) -> None:
        with patch(RUN, side_effect=[_ok(), _ok()]) as run:
            DeploymentService().apply(_instance(), _image())

        manifest = json.loads(run.call_args_list[1].kwargs["input"])
        deployment = next(item for item in manifest["items"] if item["kind"] == "Deployment")
        container = deployment["spec"]["template"]["spec"]["containers"][0]
        self.assertEqual(container["readinessProbe"]["tcpSocket"]["port"], 8000)

    def test_apply_timeout_raises_deployment_timeout_error(self) -> None:
        with patch(
            RUN,
            side_effect=[_ok(), subprocess.TimeoutExpired(["kubectl", "apply"], 60)],
        ):
            with self.assertRaises(DeploymentTimeoutError):
                DeploymentService().apply(_instance(), _image())


class DeploymentServiceNamespaceTest(unittest.TestCase):
    def test_namespace_of_gives_the_namespace_the_instance_is_deployed_in(self) -> None:
        self.assertEqual(DeploymentService().namespace_of(_instance()), "demo-abc12345")


class DeploymentServiceWaitUntilReadyTest(unittest.TestCase):
    def test_returns_deployment_result_with_namespace_and_url(self) -> None:
        service = DeploymentService()
        process = MagicMock()
        process.poll.return_value = None
        process.stderr = StringIO()

        with (
            patch.object(service, "_find_free_port", return_value=49152),
            patch(RUN, return_value=_ok()),
            patch(POPEN, return_value=process),
            patch(CONNECT, return_value=MagicMock()),
            patch("infrastructure.deployment.service.time.sleep"),
        ):
            result = service.wait_until_ready(_instance())

        self.assertEqual(
            result,
            DeploymentResult(namespace="demo-abc12345", url="http://localhost:49152"),
        )

    def test_rollout_timeout_raises_deployment_timeout_error(self) -> None:
        with patch(RUN, side_effect=subprocess.TimeoutExpired(["kubectl"], 190)):
            with self.assertRaises(DeploymentTimeoutError):
                DeploymentService().wait_until_ready(_instance())

    def test_rollout_image_pull_failure_raises_deployment_image_error(self) -> None:
        with patch(
            RUN,
            return_value=subprocess.CompletedProcess(
                [], 1, "", "ErrImagePull: failed to pull image"
            ),
        ):
            with self.assertRaises(DeploymentImageError):
                DeploymentService().wait_until_ready(_instance())

    def test_port_forward_exit_raises_deployment_resource_error(self) -> None:
        service = DeploymentService()
        process = MagicMock()
        process.poll.return_value = 1
        process.stderr = StringIO("connection refused")

        with (
            patch.object(service, "_find_free_port", return_value=49152),
            patch(RUN, return_value=_ok()),
            patch(POPEN, return_value=process),
        ):
            with self.assertRaises(DeploymentResourceError):
                service.wait_until_ready(_instance())

    def test_port_forward_dying_after_the_connection_probe_is_an_error(self) -> None:
        service = DeploymentService()
        process = MagicMock()
        process.poll.side_effect = [None, 1]
        process.stderr = StringIO("lost connection to pod")

        with (
            patch.object(service, "_find_free_port", return_value=49152),
            patch(RUN, return_value=_ok()),
            patch(POPEN, return_value=process),
            patch(CONNECT, return_value=MagicMock()),
            patch("infrastructure.deployment.service.time.sleep"),
        ):
            with self.assertRaisesRegex(DeploymentResourceError, "lost connection to pod"):
                service.wait_until_ready(_instance())

    def test_port_forward_timeout_raises_deployment_timeout_error(self) -> None:
        service = DeploymentService()
        process = MagicMock()
        process.poll.return_value = None
        process.stderr = StringIO()

        with (
            patch.object(service, "_find_free_port", return_value=49152),
            patch(RUN, return_value=_ok()),
            patch(POPEN, return_value=process),
            patch(CONNECT, side_effect=OSError),
            patch("infrastructure.deployment.service.time.sleep"),
            patch(
                "infrastructure.deployment.service.time.monotonic",
                side_effect=[0, 1, 11],
            ),
        ):
            with self.assertRaises(DeploymentTimeoutError):
                service.wait_until_ready(_instance())
