import unittest

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.routes.projects import create_projects_router
from application.project_service import ProjectService
from infrastructure.persistence import InMemoryProjectRepository
from shared import BuildResult, DeploymentResult, Project, ProjectStatus

PROJECT_ID = "a1b2c3d4e5f6478899aabbccddeeff00"
PUBLIC_FIELDS = {"id", "name", "repository_url", "status", "url", "image", "error"}


class UnusedBuilder:
    def build(self, project: Project) -> BuildResult:
        raise AssertionError(f"unexpected build for {project.id}")


class UnusedDeployer:
    def apply(self, project: Project, build_result: BuildResult) -> None:
        raise AssertionError(f"unexpected deployment of {build_result.image}")

    def wait_until_ready(self, project: Project) -> DeploymentResult:
        raise AssertionError(f"unexpected readiness wait for {project.id}")


class GetProjectApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = InMemoryProjectRepository()
        service = ProjectService(UnusedBuilder(), UnusedDeployer(), self.repository)
        app = FastAPI()
        app.include_router(create_projects_router(service))
        self.client = TestClient(app)

    def test_returns_current_state_of_a_project(self) -> None:
        self.repository.save(
            Project(
                id=PROJECT_ID,
                name="demo",
                repository_url="https://example.com/demo.git",
                port=8000,
                status=ProjectStatus.READY,
                url="http://localhost:49152",
                image=f"orbit-project:{PROJECT_ID}",
            )
        )

        response = self.client.get(f"/projects/{PROJECT_ID}")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "id": PROJECT_ID,
                "name": "demo",
                "repository_url": "https://example.com/demo.git",
                "status": "READY",
                "url": "http://localhost:49152",
                "image": f"orbit-project:{PROJECT_ID}",
                "error": None,
            },
        )

    def test_failed_project_returns_error_and_null_url(self) -> None:
        self.repository.save(
            Project(
                id=PROJECT_ID,
                name="demo",
                repository_url="https://example.com/demo.git",
                port=8000,
                status=ProjectStatus.FAILED,
                error="docker build failed",
            )
        )

        body = self.client.get(f"/projects/{PROJECT_ID}").json()

        self.assertEqual(body["status"], "FAILED")
        self.assertEqual(body["error"], "docker build failed")
        self.assertIsNone(body["url"])
        self.assertIsNone(body["image"])

    def test_response_contains_only_public_fields(self) -> None:
        self.repository.save(
            Project(
                id=PROJECT_ID,
                name="demo",
                repository_url="https://example.com/demo.git",
                port=8000,
            )
        )

        response = self.client.get(f"/projects/{PROJECT_ID}")

        self.assertEqual(set(response.json()), PUBLIC_FIELDS)

    def test_returns_404_for_unknown_id(self) -> None:
        response = self.client.get(f"/projects/{PROJECT_ID}")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.json(), {"detail": f"Project {PROJECT_ID} not found"}
          )

    def test_returns_422_for_malformed_ids(self) -> None:
        malformed_ids = [
            "abc",
            PROJECT_ID[:-1],
            PROJECT_ID + "0",
            PROJECT_ID.upper(),
            "a1b2c3d4-e5f6-4788-99aa-bbccddeeff00",
            "z" * 32,
        ]
        for project_id in malformed_ids:
            with self.subTest(project_id=project_id):
                response = self.client.get(f"/projects/{project_id}")
                self.assertEqual(response.status_code, 422)