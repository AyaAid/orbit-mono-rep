import json
import re
import socket
import subprocess
import time

from shared import (
    BuildResult,
    DeploymentError,
    DeploymentImageError,
    DeploymentResourceError,
    DeploymentResult,
    DeploymentTimeoutError,
    Instance,
)

_IMAGE_ERROR_MARKERS = (
    "errimagepull",
    "errimageneverpull",
    "imagepullbackoff",
    "invalidimagename",
    "imageinspecterror",
    "failed to pull image",
)


PORT_FORWARD_SETTLE_SECONDS = 0.5


class DeploymentService:
    def __init__(self) -> None:
        self._port_forwards: dict[str, subprocess.Popen] = {}

    def namespace_of(self, instance: Instance) -> str:
        return _namespace_name(instance.name, instance.id)

    def apply(self, instance: Instance, build_result: BuildResult) -> None:
        if not build_result.image.strip():
            raise DeploymentImageError("Container image reference must not be empty.")

        self._run(
            ["minikube", "image", "load", build_result.image],
            timeout=300,
            failure_cls=DeploymentImageError,
        )

        namespace = self.namespace_of(instance)
        labels = {"app": instance.id}
        resources = {
            "apiVersion": "v1",
            "kind": "List",
            "items": [
                {
                    "apiVersion": "v1",
                    "kind": "Namespace",
                    "metadata": {"name": namespace},
                },
                {
                    "apiVersion": "apps/v1",
                    "kind": "Deployment",
                    "metadata": {"name": "app", "namespace": namespace},
                    "spec": {
                        "replicas": 1,
                        "selector": {"matchLabels": labels},
                        "template": {
                            "metadata": {"labels": labels},
                            "spec": {
                                "containers": [
                                    {
                                        "name": "app",
                                        "image": build_result.image,
                                        "imagePullPolicy": "Never",
                                        "ports": [{"containerPort": instance.port}],
                                        "readinessProbe": {
                                            "tcpSocket": {"port": instance.port},
                                            "periodSeconds": 1,
                                        },
                                    }
                                ]
                            },
                        },
                    },
                },
                {
                    "apiVersion": "v1",
                    "kind": "Service",
                    "metadata": {"name": "app", "namespace": namespace},
                    "spec": {
                        "type": "ClusterIP",
                        "selector": labels,
                        "ports": [
                            {
                                "port": instance.port,
                                "targetPort": instance.port,
                                "protocol": "TCP",
                            }
                        ],
                    },
                },
            ],
        }

        self._run(
            ["kubectl", "--context=minikube", "apply", "-f", "-"],
            input=json.dumps(resources),
            timeout=60,
        )

    def wait_until_ready(self, instance: Instance) -> DeploymentResult:
        namespace = self.namespace_of(instance)
        self._run(
            [
                "kubectl",
                "--context=minikube",
                "rollout",
                "status",
                "deployment/app",
                "--namespace",
                namespace,
                "--timeout=180s",
            ],
            timeout=190,
        )

        self.stop_port_forward(instance.id)

        local_port = self._find_free_port()

        command = [
            "kubectl",
            "--context=minikube",
            "port-forward",
            "service/app",
            f"{local_port}:{instance.port}",
            "--namespace",
            namespace,
        ]

        try:
            process = subprocess.Popen(
                command,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                text=True,
            )
        except FileNotFoundError as exc:
            raise DeploymentResourceError(
                "kubectl is not installed or is not available on PATH."
            ) from exc

        self._port_forwards[instance.id] = process

        # Wait briefly for kubectl to establish the forwarding listener.
        deadline = time.monotonic() + 10

        while time.monotonic() < deadline:
            if process.poll() is not None:
                stderr = process.stderr.read() if process.stderr else ""
                self._port_forwards.pop(instance.id, None)
                raise DeploymentResourceError(f"kubectl port-forward failed: {stderr.strip()}")

            try:
                with socket.create_connection(("127.0.0.1", local_port), timeout=0.2):
                    pass
            except OSError:
                time.sleep(0.1)
                continue

            time.sleep(PORT_FORWARD_SETTLE_SECONDS)
            if process.poll() is not None:
                stderr = process.stderr.read() if process.stderr else ""
                self._port_forwards.pop(instance.id, None)
                raise DeploymentResourceError(f"kubectl port-forward failed: {stderr.strip()}")
            return DeploymentResult(
                namespace=namespace,
                url=f"http://localhost:{local_port}",
            )

        self.stop_port_forward(instance.id)
        raise DeploymentTimeoutError(f"Port forwarding did not start on localhost:{local_port}.")

    def stop_port_forward(self, instance_id: str) -> None:
        process = self._port_forwards.pop(instance_id, None)

        if process is not None and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()

        if process is not None and process.stderr is not None:
            process.stderr.close()

    @staticmethod
    def _find_free_port() -> int:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.bind(("127.0.0.1", 0))
            return sock.getsockname()[1]

    @staticmethod
    def _run(
        command: list[str],
        *,
        timeout: int,
        input: str | None = None,
        failure_cls: type[DeploymentError] | None = None,
    ) -> str:
        try:
            result = subprocess.run(
                command,
                input=input,
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
            )
        except FileNotFoundError as exc:
            raise DeploymentResourceError(
                f"{command[0]} is not installed or is not available on PATH."
            ) from exc
        except subprocess.TimeoutExpired as exc:
            raise DeploymentTimeoutError(
                f"Command {' '.join(command)} exceeded the {timeout}-second time limit."
            ) from exc

        if result.returncode:
            detail = result.stderr.strip() or result.stdout.strip()
            error_cls = failure_cls or (
                DeploymentImageError if _is_image_error(detail) else DeploymentResourceError
            )
            raise error_cls(f"Command {' '.join(command)} failed: {detail}")

        return result.stdout


def _is_image_error(detail: str) -> bool:
    lowered = detail.lower()
    return any(marker in lowered for marker in _IMAGE_ERROR_MARKERS)


def _namespace_name(name: str, instance_id: str) -> str:
    slug = re.sub(r"[^a-z0-9-]+", "-", name.lower()).strip("-")
    slug = re.sub(r"-+", "-", slug)[:40].strip("-") or "project"
    return f"{slug}-{instance_id[:8]}"
