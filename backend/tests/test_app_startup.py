import importlib
import os
import sys
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from api.settings import ConfigurationError, Settings

TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL")
UNREACHABLE_DATABASE_URL = "postgresql://orbit:s3cr3t@127.0.0.1:1/orbit"


def environment_without_database_url() -> dict[str, str]:
    return {key: value for key, value in os.environ.items() if key != "DATABASE_URL"}


class AppStartupTests(unittest.TestCase):
    def test_module_imports_without_a_database(self) -> None:
        with patch.dict(os.environ, environment_without_database_url(), clear=True):
            sys.modules.pop("api.main", None)
            module = importlib.import_module("api.main")

        self.assertTrue(callable(module.create_app))

    def test_create_app_without_database_url_is_a_clear_error(self) -> None:
        from api.main import create_app

        with patch.dict(os.environ, environment_without_database_url(), clear=True):
            with self.assertRaisesRegex(ConfigurationError, "DATABASE_URL"):
                create_app()

    def test_unreachable_database_is_a_clear_error(self) -> None:
        from api.main import open_database

        with self.assertRaises(ConfigurationError) as caught:
            open_database(UNREACHABLE_DATABASE_URL, timeout=1)

        message = str(caught.exception)
        self.assertIn("Cannot connect to PostgreSQL", message)
        self.assertNotIn("s3cr3t", message)


@unittest.skipUnless(TEST_DATABASE_URL, "TEST_DATABASE_URL is not set")
class AppWithDatabaseTests(unittest.TestCase):
    def test_app_starts_and_serves_requests(self) -> None:
        from api.main import create_app

        app = create_app(Settings(database_url=TEST_DATABASE_URL))

        with TestClient(app) as client:
            self.assertEqual(client.get("/").status_code, 200)
            self.assertEqual(client.get(f"/instances/{'f' * 32}").status_code, 404)

    def test_startup_fails_instances_left_in_an_intermediate_status(self) -> None:
        from api.main import create_app, open_database
        from infrastructure.persistence.postgres import (
            PostgresInstanceRepository,
            PostgresProjectRepository,
        )
        from shared import Instance, InstanceStatus

        pool = open_database(TEST_DATABASE_URL)
        try:
            with pool.connection() as connection:
                connection.execute("DROP TABLE IF EXISTS instances, environments, projects")
                from infrastructure.persistence.postgres import create_schema

                create_schema(connection)
            default = PostgresProjectRepository(pool)
            from application.instance_service import InstanceService

            service = InstanceService(
                object(), object(), PostgresInstanceRepository(pool), projects=default
            )
            stuck = Instance(
                id="a" * 32,
                name="demo",
                repository_url="repo",
                port=8000,
                environment_id=service.default_environment.id,
                status=InstanceStatus.BUILDING,
            )
            PostgresInstanceRepository(pool).save(stuck)
        finally:
            pool.close()

        app = create_app(Settings(database_url=TEST_DATABASE_URL))
        with TestClient(app) as client:
            body = client.get(f"/instances/{'a' * 32}").json()

        self.assertEqual(body["status"], "FAILED")
        self.assertEqual(body["error"], "Interrupted by an API restart.")


if __name__ == "__main__":
    unittest.main()
