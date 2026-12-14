import unittest

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.routes.projects import create_projects_router
from application.project_service import ProjectService
from infrastructure.persistence import InMemoryProjectRepository
from shared import BuildResult, DeploymentResult, Project


class ProjectsApiTests(unittest.TestCase):
    def test_post_project_returns_ready_status_and_built_image(self) -> None:
        class Builder:
            def build(self, project: Project) -> BuildResult:
                return BuildResult(image=f"orbit-project:{project.id}")

        class Deployer:
            def apply(self, project: Project, build_result: BuildResult) -> None:
                if build_result.image != f"orbit-project:{project.id}":
                    raise AssertionError("deployment must receive the built image")
                return None

            def wait_until_ready(self, project: Project) -> DeploymentResult:
                return DeploymentResult(url=f"http://localhost:{project.port}")

        app = FastAPI()
        app.include_router(
            create_projects_router(ProjectService(Builder(), Deployer(), InMemoryProjectRepository()))
        )
        response = TestClient(app).post(
            "/projects",
            json={
                "name": "fastapi-demo",
                "repository_url": "https://example.com/fastapi-demo.git",
                "port": 8000,
            },
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["status"], "READY")
        self.assertTrue(response.json()["image"].startswith("orbit-project:"))
