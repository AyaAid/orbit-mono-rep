import unittest

from application.project_service import ProjectService
from infrastructure.persistence import InMemoryProjectRepository
from shared import (
    BuildError,
    BuildResult,
    DeploymentResult,
    Project,
    ProjectStatus,
)


class ProjectServiceTests(unittest.TestCase):
    def test_create_project_runs_build_and_deployment_lifecycle(self) -> None:
        statuses: list[ProjectStatus] = []

        class Builder:
            def build(self, project: Project) -> BuildResult:
                statuses.append(project.status)
                return BuildResult(image="orbit-project:test")

        class Deployer:
            def apply(self, project: Project, build_result: BuildResult) -> None:
                if project.status is not ProjectStatus.DEPLOYING:
                    raise AssertionError("project must be DEPLOYING before apply")
                if build_result.image != "orbit-project:test":
                    raise AssertionError("apply must receive the built image")
                statuses.append(project.status)

            def wait_until_ready(self, project: Project) -> DeploymentResult:
                if project.status is not ProjectStatus.STARTING:
                    raise AssertionError("project must be STARTING before readiness")
                statuses.append(project.status)
                return DeploymentResult(url="http://localhost:8000")

        service = ProjectService(Builder(), Deployer(), InMemoryProjectRepository())
        project = service.create_project(
            name="demo",
            repository_url="https://example.com/demo.git",
            port=8000,
        )

        self.assertEqual(
            statuses,
            [
                ProjectStatus.BUILDING,
                ProjectStatus.DEPLOYING,
                ProjectStatus.STARTING,
            ],
        )
        self.assertEqual(project.status, ProjectStatus.READY)
        self.assertEqual(project.image, "orbit-project:test")
        self.assertEqual(project.url, "http://localhost:8000")

    def test_build_failure_marks_project_failed_and_propagates(self) -> None:
        captured: list[Project] = []

        class Builder:
            def build(self, project: Project) -> BuildResult:
                captured.append(project)
                raise BuildError("docker build failed")

        class Deployer:
            def apply(self, project: Project, build_result: BuildResult) -> None:
                raise AssertionError(
                    f"unexpected deployment for {project.id}: {build_result.image}"
                )

            def wait_until_ready(self, project: Project) -> DeploymentResult:
                raise AssertionError(f"unexpected readiness wait for {project.id}")

        with self.assertRaisesRegex(BuildError, "docker build failed"):
            ProjectService(Builder(), Deployer(), InMemoryProjectRepository()).create_project(
                name="demo",
                repository_url="https://example.com/demo.git",
                port=8000,
            )

        self.assertEqual(captured[0].status, ProjectStatus.FAILED)
