import unittest

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.routes.instances import create_instances_router
from application.instance_service import InstanceService
from infrastructure.persistence import (
    InMemoryInstanceRepository,
    InMemoryProjectRepository,
)
from shared import (
    BuildResult,
    DeploymentResult,
    Instance,
    InstanceStatus,
    redact_secrets,
)

INSTANCE_ID = "a1b2c3d4e5f6478899aabbccddeeff00"
PRIVATE_URL = "https://victoria:ghp_s3cr3t@github.com/victoria/private-app.git"


class UnusedBuilder:
    def build(self, instance: Instance) -> BuildResult:
        raise AssertionError("unexpected build")


class UnusedDeployer:
    def namespace_of(self, instance: Instance) -> str:
        return "demo-abc12345"

    def apply(self, instance: Instance, build_result: BuildResult) -> None:
        raise AssertionError("unexpected deployment")

    def wait_until_ready(self, instance: Instance) -> DeploymentResult:
        raise AssertionError("unexpected readiness wait")


class RedactSecretsTests(unittest.TestCase):
    def test_hides_url_credentials(self) -> None:
        self.assertEqual(
            redact_secrets(PRIVATE_URL),
            "https://***@github.com/victoria/private-app.git",
        )

    def test_keeps_urls_without_credentials(self) -> None:
        url = "https://github.com/victoria/public-app.git"

        self.assertEqual(redact_secrets(url), url)


class ResponseSecretsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = InMemoryInstanceRepository()
        service = InstanceService(
            UnusedBuilder(),
            UnusedDeployer(),
            self.repository,
            projects=InMemoryProjectRepository(),
        )
        self.repository.save(
            Instance(
                id=INSTANCE_ID,
                name="private-app",
                repository_url=PRIVATE_URL,
                port=8000,
                environment_id=service.default_environment.id,
                status=InstanceStatus.READY,
            )
        )
        app = FastAPI()
        app.include_router(create_instances_router(service))
        self.client = TestClient(app)

    def test_response_hides_the_repository_token(self) -> None:
        response = self.client.get(f"/instances/{INSTANCE_ID}")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["repository_url"],
            "https://***@github.com/victoria/private-app.git",
        )
        self.assertNotIn("ghp_s3cr3t", response.text)

    def test_storage_keeps_the_full_url_for_the_build(self) -> None:
        self.client.get(f"/instances/{INSTANCE_ID}")

        self.assertEqual(self.repository.get(INSTANCE_ID).repository_url, PRIVATE_URL)


if __name__ == "__main__":
    unittest.main()
