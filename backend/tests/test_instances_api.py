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


class InstancesApiTests(unittest.TestCase):
    def setUp(self) -> None:
        class Builder:
            def build(self, instance: Instance) -> BuildResult:
                return BuildResult(image=f"orbit-project:{instance.id}")

        class Deployer:
            def apply(self, instance: Instance, build_result: BuildResult) -> None:
                if build_result.image != f"orbit-project:{instance.id}":
                    raise AssertionError("deployment must receive the built image")

            def wait_until_ready(self, instance: Instance) -> DeploymentResult:
                return DeploymentResult(
                    namespace="demo-abc12345",
                    url=f"http://localhost:{instance.port}",
                )

        self.repository = InMemoryInstanceRepository()
        self.service = InstanceService(
            Builder(),
            Deployer(),
            self.repository,
            projects=InMemoryProjectRepository(),
        )
        app = FastAPI()
        app.include_router(create_instances_router(self.service))
        self.client = TestClient(app)

    def test_post_instance_returns_ready_status_and_associations(self) -> None:
        response = self.client.post(
            "/instances",
            json={
                "name": "fastapi-demo",
                "repository_url": "https://example.com/fastapi-demo.git",
                "port": 8000,
            },
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["status"], "READY")
        self.assertTrue(response.json()["image"].startswith("orbit-project:"))
        self.assertEqual(response.json()["project_id"], "default")
        self.assertEqual(
            response.json()["environment_id"],
            self.service.default_environment.id,
        )
        self.assertIsNotNone(self.repository.get(response.json()["id"]))

    def test_legacy_projects_post_path_remains_available(self) -> None:
        response = self.client.post(
            "/projects",
            json={
                "name": "fastapi-demo",
                "repository_url": "https://example.com/fastapi-demo.git",
                "port": 8000,
            },
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["project_id"], "default")
