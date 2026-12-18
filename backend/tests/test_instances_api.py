import unittest
from concurrent.futures import ThreadPoolExecutor

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.routes.instances import create_instances_router
from application.instance_service import InstanceService
from infrastructure.persistence import (
    InMemoryInstanceRepository,
    InMemoryProjectRepository,
)
from shared import BuildError, BuildResult, DeploymentResult, Instance

CREATE_BODY = {
    "name": "fastapi-demo",
    "repository_url": "https://example.com/fastapi-demo.git",
    "port": 8000,
}


class InstancesApiTests(unittest.TestCase):
    def setUp(self) -> None:
        test = self
        self.builder_error = None

        class Builder:
            def build(self, instance: Instance) -> BuildResult:
                if test.builder_error is not None:
                    raise test.builder_error
                return BuildResult(image=f"orbit-project:{instance.id}")

        class Deployer:
            def namespace_of(self, instance: Instance) -> str:
                return "demo-abc12345"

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

    def test_post_instance_returns_queued_status_and_associations(self) -> None:
        response = self.client.post(
            "/instances",
            json={
                "name": "fastapi-demo",
                "repository_url": "https://example.com/fastapi-demo.git",
                "port": 8000,
            },
        )

        self.assertEqual(response.status_code, 202)
        self.assertEqual(response.json()["status"], "QUEUED")
        self.assertIsNone(response.json()["image"])
        self.assertEqual(response.json()["project_id"], "default")
        self.assertEqual(
            response.json()["environment_id"],
            self.service.default_environment.id,
        )
        self.assertIsNotNone(self.repository.get(response.json()["id"]))

    def test_instance_reaches_ready_after_the_response(self) -> None:
        created = self.client.post("/instances", json=CREATE_BODY).json()

        fetched = self.client.get(f"/instances/{created['id']}").json()

        self.assertEqual(fetched["status"], "READY")
        self.assertTrue(fetched["image"].startswith("orbit-project:"))
        self.assertEqual(fetched["url"], "http://localhost:8000")

    def test_build_failure_is_reported_as_failed_instance_not_502(self) -> None:
        self.builder_error = BuildError("The cloned repository must contain a Dockerfile.")

        response = self.client.post("/instances", json=CREATE_BODY)
        fetched = self.client.get(f"/instances/{response.json()['id']}").json()

        self.assertEqual(response.status_code, 202)
        self.assertEqual(fetched["status"], "FAILED")
        self.assertEqual(fetched["error"], "The cloned repository must contain a Dockerfile.")

    def test_parallel_creations_both_reach_ready(self) -> None:
        with ThreadPoolExecutor(max_workers=2) as pool:
            responses = list(
                pool.map(lambda _: self.client.post("/instances", json=CREATE_BODY), range(2))
            )

        ids = {response.json()["id"] for response in responses}
        self.assertEqual(len(ids), 2)
        for instance_id in ids:
            self.assertEqual(self.client.get(f"/instances/{instance_id}").json()["status"], "READY")

    def test_legacy_projects_post_path_remains_available(self) -> None:
        response = self.client.post(
            "/projects",
            json={
                "name": "fastapi-demo",
                "repository_url": "https://example.com/fastapi-demo.git",
                "port": 8000,
            },
        )

        self.assertEqual(response.status_code, 202)
        self.assertEqual(response.json()["project_id"], "default")
