import unittest
from datetime import UTC, datetime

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
)

INSTANCE_ID = "a1b2c3d4e5f6478899aabbccddeeff00"
PUBLIC_FIELDS = {
    "id",
    "name",
    "repository_url",
    "environment_id",
    "project_id",
    "status",
    "url",
    "image",
    "error",
    "namespace",
    "failed_step",
    "created_at",
}


class UnusedBuilder:
    def build(self, instance: Instance) -> BuildResult:
        raise AssertionError(f"unexpected build for {instance.id}")


class UnusedDeployer:
    def namespace_of(self, instance: Instance) -> str:
        return "demo-abc12345"

    def apply(self, instance: Instance, build_result: BuildResult) -> None:
        raise AssertionError(f"unexpected deployment of {build_result.image}")

    def wait_until_ready(self, instance: Instance) -> DeploymentResult:
        raise AssertionError(f"unexpected readiness wait for {instance.id}")


class GetInstanceApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = InMemoryInstanceRepository()
        self.service = InstanceService(
            UnusedBuilder(),
            UnusedDeployer(),
            self.repository,
            projects=InMemoryProjectRepository(),
        )
        app = FastAPI()
        app.include_router(create_instances_router(self.service))
        self.client = TestClient(app)

    def test_returns_current_state_of_an_instance(self) -> None:
        self.repository.save(
            Instance(
                id=INSTANCE_ID,
                name="demo",
                repository_url="https://example.com/demo.git",
                port=8000,
                environment_id=self.service.default_environment.id,
                status=InstanceStatus.READY,
                url="http://localhost:49152",
                image=f"orbit-project:{INSTANCE_ID}",
                namespace="demo-a1b2c3d4",
                created_at=datetime(2026, 12, 17, 9, 30, tzinfo=UTC),
            )
        )

        response = self.client.get(f"/instances/{INSTANCE_ID}")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "id": INSTANCE_ID,
                "name": "demo",
                "repository_url": "https://example.com/demo.git",
                "environment_id": self.service.default_environment.id,
                "project_id": "default",
                "status": "READY",
                "url": "http://localhost:49152",
                "image": f"orbit-project:{INSTANCE_ID}",
                "error": None,
                "namespace": "demo-a1b2c3d4",
                "failed_step": None,
                "created_at": "2026-12-17T09:30:00Z",
            },
        )

    def test_failed_instance_returns_error_and_null_url(self) -> None:
        self.repository.save(
            Instance(
                id=INSTANCE_ID,
                name="demo",
                repository_url="https://example.com/demo.git",
                port=8000,
                environment_id=self.service.default_environment.id,
                status=InstanceStatus.FAILED,
                error="docker build failed",
                failed_step=InstanceStatus.BUILDING,
            )
        )

        body = self.client.get(f"/instances/{INSTANCE_ID}").json()

        self.assertEqual(body["status"], "FAILED")
        self.assertEqual(body["error"], "docker build failed")
        self.assertIsNone(body["url"])
        self.assertIsNone(body["image"])
        self.assertIsNone(body["namespace"])
        self.assertEqual(body["failed_step"], "BUILDING")

    def test_response_contains_only_public_fields(self) -> None:
        self.repository.save(
            Instance(
                id=INSTANCE_ID,
                name="demo",
                repository_url="https://example.com/demo.git",
                port=8000,
                environment_id=self.service.default_environment.id,
            )
        )

        response = self.client.get(f"/instances/{INSTANCE_ID}")

        self.assertEqual(set(response.json()), PUBLIC_FIELDS)

    def test_returns_404_for_unknown_instance_id(self) -> None:
        response = self.client.get(f"/instances/{INSTANCE_ID}")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.json(),
            {"detail": f"Instance {INSTANCE_ID} not found"},
        )

    def test_returns_422_for_malformed_instance_ids(self) -> None:
        malformed_ids = [
            "abc",
            INSTANCE_ID[:-1],
            INSTANCE_ID + "0",
            INSTANCE_ID.upper(),
            "a1b2c3d4-e5f6-4788-99aa-bbccddeeff00",
            "z" * 32,
        ]
        for instance_id in malformed_ids:
            with self.subTest(instance_id=instance_id):
                response = self.client.get(f"/instances/{instance_id}")
                self.assertEqual(response.status_code, 422)

    def test_legacy_project_get_path_remains_available(self) -> None:
        self.repository.save(
            Instance(
                id=INSTANCE_ID,
                name="demo",
                repository_url="https://example.com/demo.git",
                port=8000,
                environment_id=self.service.default_environment.id,
            )
        )

        response = self.client.get(f"/projects/{INSTANCE_ID}")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["id"], INSTANCE_ID)
