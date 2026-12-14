import unittest

from infrastructure.persistence import InMemoryProjectRepository
from shared import Project, ProjectStatus

PROJECT_ID = "a1b2c3d4e5f6478899aabbccddeeff00"

def make_project() -> Project:
    return Project(
        id= PROJECT_ID,
        name="demo",
        repository_url="https://example.com/demo.git",
        port=8000,
    )

class InMemoryProjectRepositoryTests(unittest.TestCase):
    def test_get_returns_saved_project(self) -> None:
        repository = InMemoryProjectRepository()
        repository.save(make_project())

        project = repository.get(PROJECT_ID)

        self.assertIsNotNone(project)
        self.assertEqual(project.name, "demo")

    def test_get_returns_none_for_unknown_id(self) -> None:
        repository = InMemoryProjectRepository()

        self.assertIsNone(repository.get(PROJECT_ID))

    def test_changes_are_visible_only_after_save(self) -> None:
        repository = InMemoryProjectRepository()
        project = make_project()
        repository.save(project)

        project.status = ProjectStatus.BUILDING
        self.assertEqual(repository.get(PROJECT_ID).status, ProjectStatus.QUEUED)

        repository.save(project)
        self.assertEqual(repository.get(PROJECT_ID).status, ProjectStatus.BUILDING)