import unittest

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.routes.instances import create_instances_router
from application.instance_service import InstanceService
from infrastructure.persistence import (
    InMemoryInstanceRepository,
    InMemoryProjectRepository,
)
from shared import BuildResult, DeploymentResult, Instance

VALID_URL = "https://github.com/user/demo.git"


class Builder:
    def build(self, instance: Instance) -> BuildResult:
        return BuildResult(image=f"orbit-project:{instance.id}")


class Deployer:
    def namespace_of(self, instance: Instance) -> str:
        return "demo-abc12345"

    def apply(self, instance: Instance, build_result: BuildResult) -> None:
        return None

    def wait_until_ready(self, instance: Instance) -> DeploymentResult:
        return DeploymentResult(
            namespace="demo-abc12345",
            url=f"http://localhost:{instance.port}",
        )


class CreateInstanceValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = InMemoryInstanceRepository()
        service = InstanceService(
            Builder(),
            Deployer(),
            self.repository,
            projects=InMemoryProjectRepository(),
        )
        app = FastAPI()
        app.include_router(create_instances_router(service))
        self.client = TestClient(app)

    def post(self, **fields):
        return self.client.post(
            "/instances", json={"name": "demo", "repository_url": VALID_URL, **fields}
        )

    def test_port_is_optional_and_defaults_to_8000(self) -> None:
        response = self.post()

        self.assertEqual(response.status_code, 202)
        stored = self.repository.get(response.json()["id"])
        self.assertEqual(stored.port, 8000)
        self.assertEqual(stored.url, "http://localhost:8000")

    def test_accepts_lowercase_digits_and_hyphens_in_name(self) -> None:
        for name in ("demo", "my-app-2", "a", "123", "a" * 63):
            with self.subTest(name=name):
                self.assertEqual(self.post(name=name).status_code, 202)

    def test_rejects_invalid_name(self) -> None:
        for name in ("Demo", "my_app", "my app", "démo", "app/../x", "", "a" * 64):
            with self.subTest(name=name):
                self.assertEqual(self.post(name=name).status_code, 422)

    def test_accepts_http_and_https_git_urls(self) -> None:
        for url in (
            VALID_URL,
            "http://git.example.com/user/demo",
            "https://user:token@github.com/user/private.git",
            f"  {VALID_URL}  ",
        ):
            with self.subTest(url=url):
                self.assertEqual(self.post(repository_url=url).status_code, 202)

    def test_rejects_non_http_repository_url(self) -> None:
        for url in (
            "",
            "   ",
            "git@github.com:user/demo.git",
            "ssh://git@github.com/user/demo.git",
            "file:///etc",
            "/srv/repos/demo",
            "ftp://example.com/demo.git",
            "github.com/user/demo",
            "https://",
            "http:///demo",
            "--upload-pack=touch /tmp/pwned",
        ):
            with self.subTest(url=url):
                self.assertEqual(self.post(repository_url=url).status_code, 422)

    def test_rejects_out_of_range_port(self) -> None:
        for port in (0, -1, 65536, "abc"):
            with self.subTest(port=port):
                self.assertEqual(self.post(port=port).status_code, 422)

    def test_invalid_request_does_not_create_an_instance(self) -> None:
        self.post(name="Not Valid")

        self.assertEqual(self.repository._instances, {})
