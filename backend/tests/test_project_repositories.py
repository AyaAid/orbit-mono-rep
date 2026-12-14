import os
import unittest

import psycopg
from psycopg_pool import ConnectionPool

from infrastructure.persistence import InMemoryProjectRepository
from infrastructure.persistence.postgres import (
    PostgresProjectRepository,
    create_schema,
)
from shared import Environment, Project

TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL")


def environment_names(project: Project) -> list[str]:
    return sorted(environment.name for environment in project.environments)


def environments_by_name(project: Project) -> dict[str, Environment]:
    return {environment.name: environment for environment in project.environments}


class ProjectRepositoryContract:
    """Behaviour every ProjectRepository implementation must have.

    Subclasses provide `self.repository` in setUp().
    """

    repository: object

    def test_get_returns_none_for_unknown_id(self) -> None:
        self.assertIsNone(self.repository.get("unknown"))

    def test_get_returns_the_project_with_its_environments(self) -> None:
        project = Project.create(name="default", project_id="default")
        project.environments.append(
            Environment(id="environment-staging", name="staging", project_id="default")
        )

        self.repository.save(project)
        stored = self.repository.get("default")

        self.assertEqual(stored.id, "default")
        self.assertEqual(stored.name, "default")
        self.assertEqual(environment_names(stored), ["main", "staging"])
        self.assertEqual(
            environments_by_name(stored)["main"], project.main_environment
        )

    def test_saving_again_keeps_the_same_environment_ids(self) -> None:
        project = Project.create(name="default", project_id="default")
        self.repository.save(project)

        self.repository.save(project)

        self.assertEqual(
            self.repository.get("default").main_environment.id,
            project.main_environment.id,
        )

    def test_changes_are_visible_only_after_save(self) -> None:
        project = Project.create(name="default", project_id="default")
        self.repository.save(project)

        project.name = "renamed"
        project.environments.append(
            Environment(id="environment-staging", name="staging", project_id="default")
        )

        stored = self.repository.get("default")
        self.assertEqual(stored.name, "default")
        self.assertEqual(environment_names(stored), ["main"])

    def test_get_by_environment_returns_the_owning_project(self) -> None:
        project = Project.create(name="default", project_id="default")
        self.repository.save(project)

        owner = self.repository.get_by_environment(project.main_environment.id)

        self.assertEqual(owner.id, "default")

    def test_get_by_environment_returns_none_for_unknown_environment(self) -> None:
        self.assertIsNone(self.repository.get_by_environment("unknown"))


class InMemoryProjectRepositoryTests(ProjectRepositoryContract, unittest.TestCase):
    def setUp(self) -> None:
        self.repository = InMemoryProjectRepository()


@unittest.skipUnless(TEST_DATABASE_URL, "TEST_DATABASE_URL is not set")
class PostgresProjectRepositoryTests(ProjectRepositoryContract, unittest.TestCase):
    def setUp(self) -> None:
        with psycopg.connect(TEST_DATABASE_URL, autocommit=True) as connection:
            connection.execute(
                "DROP TABLE IF EXISTS instances, environments, projects"
            )
            create_schema(connection)
        self.pool = ConnectionPool(TEST_DATABASE_URL, min_size=1, max_size=2)
        self.repository = PostgresProjectRepository(self.pool)

    def tearDown(self) -> None:
        self.pool.close()

    def test_saved_project_survives_a_restart(self) -> None:
        project = Project.create(name="default", project_id="default")
        self.repository.save(project)

        self.pool.close()
        self.pool = ConnectionPool(TEST_DATABASE_URL, min_size=1, max_size=2)
        restarted = PostgresProjectRepository(self.pool)

        self.assertEqual(
            restarted.get("default").main_environment.id,
            project.main_environment.id,
        )


if __name__ == "__main__":
    unittest.main()
