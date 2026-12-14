import unittest
from dataclasses import replace

from application.project_service import ProjectService
from infrastructure.persistence import InMemoryProjectRepository
from shared import (
    BuildError,
    BuildResult,
    DeploymentResult,
    Project,
    ProjectNotFoundError,
    ProjectStatus,
)

PROJECT_ID = "a1b2c3d4e5f6478899aabbccddeeff00"


class FakeBuilder:
    def build(self, project: Project) -> BuildResult:
        return BuildResult(image=f"orbit-project:{project.id}")


class FailingBuilder:
    def build(self, project: Project) -> BuildResult:
        raise BuildError("docker build failed")

class LeakingBuilder:
    def __init__(self, message: str) -> None:
        self._message = message

    def build(self, project: Project) -> BuildResult:
        raise BuildError(self._message)

class FakeDeployer:
    def apply(self, project: Project, build_result: BuildResult) -> None:
        return None

    def wait_until_ready(self, project: Project) -> DeploymentResult:
        return DeploymentResult(url="http://localhost:49152")


class RecordingRepository(InMemoryProjectRepository):
    """Keeps a copy of every version of a project passed to save()."""

    def __init__(self) -> None:
        super().__init__()
        self.saved: list[Project] = []

    def save(self, project: Project) -> None:
        self.saved.append(replace(project))
        super().save(project)


class ProjectServiceStorageTests(unittest.TestCase):
    def test_create_project_saves_every_status(self) -> None:
        repository = RecordingRepository()
        service = ProjectService(FakeBuilder(), FakeDeployer(), repository)

        project = service.create_project(
            name="demo",
            repository_url="https://example.com/demo.git",
            port=8000,
        )

        self.assertEqual(
            [saved.status for saved in repository.saved],
            [
                ProjectStatus.QUEUED,
                ProjectStatus.BUILDING,
                ProjectStatus.DEPLOYING,
                ProjectStatus.STARTING,
                ProjectStatus.READY,
            ],
        )
        self.assertEqual(repository.get(project.id), project)

    def test_failed_project_is_saved_with_its_error(self) -> None:
        repository = RecordingRepository()
        service = ProjectService(FailingBuilder(), FakeDeployer(), repository)

        with self.assertRaises(BuildError):
            service.create_project(
                name="demo",
                repository_url="https://example.com/demo.git",
                port=8000,
            )

        stored = repository.get(repository.saved[-1].id)
        self.assertEqual(stored.status, ProjectStatus.FAILED)
        self.assertEqual(stored.error, "docker build failed")
        self.assertIsNone(stored.url)

    def test_get_project_returns_stored_project(self) -> None:
        repository = InMemoryProjectRepository()
        repository.save(
            Project(
                id=PROJECT_ID,
                name="demo",
                repository_url="https://example.com/demo.git",
                port=8000,
            )
        )
        service = ProjectService(FakeBuilder(), FakeDeployer(), repository)

        self.assertEqual(service.get_project(PROJECT_ID).name, "demo")

    def test_get_project_raises_not_found_for_unknown_id(self) -> None:
        service = ProjectService(
            FakeBuilder(), FakeDeployer(), InMemoryProjectRepository()
        )

        with self.assertRaises(ProjectNotFoundError) as context:
            service.get_project(PROJECT_ID)

        self.assertEqual(str(context.exception), f"Project {PROJECT_ID} not found")

    def test_failed_project_error_hides_url_credentials(self) -> None:
        cases = { "git clone https://user:s3cr3t-token@example.com/demo.git failed":
                  "git clone https://***@example.com/demo.git failed", 
                  "DATABASE_URL=postgresql://app:password@postgres:5432/app":
                  "DATABASE_URL=postgresql://***@postgres:5432/app",
                  "git clone https://example.com/demo.git failed":
                  "git clone https://example.com/demo.git failed",
          }
        for message, expected in cases.items():
            with self.subTest(message=message):
                repository = RecordingRepository()
                service = ProjectService(
                    LeakingBuilder(message), FakeDeployer(), repository
                )

                with self.assertRaises(BuildError):
                    service.create_project(
                        name="demo",
                        repository_url="https://example.com/demo.git",
                        port=8000,
                    )

                stored = repository.get(repository.saved[-1].id)
                self.assertEqual(stored.error, expected)