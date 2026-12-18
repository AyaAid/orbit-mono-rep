import os
import unittest

import psycopg

from infrastructure.persistence.postgres import create_schema

TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL")


@unittest.skipUnless(TEST_DATABASE_URL, "TEST_DATABASE_URL is not set")
class CreateSchemaTests(unittest.TestCase):
    def setUp(self) -> None:
        self.connection = psycopg.connect(TEST_DATABASE_URL, autocommit=True)
        self.connection.execute("DROP TABLE IF EXISTS instances, environments, projects")

    def tearDown(self) -> None:
        self.connection.close()

    def columns_of(self, table: str) -> set[str]:
        rows = self.connection.execute(
            "SELECT column_name FROM information_schema.columns"
            " WHERE table_schema = 'public' AND table_name = %s",
            (table,),
        ).fetchall()
        return {row[0] for row in rows}

    def test_creates_the_three_tables(self) -> None:
        create_schema(self.connection)

        self.assertEqual(
            self.columns_of("projects"),
            {"id", "name", "created_at", "updated_at"},
        )
        self.assertEqual(
            self.columns_of("environments"),
            {"id", "project_id", "name", "created_at", "updated_at"},
        )
        self.assertEqual(
            self.columns_of("instances"),
            {
                "id",
                "environment_id",
                "name",
                "repository_url",
                "port",
                "status",
                "url",
                "image",
                "error",
                "namespace",
                "failed_step",
                "created_at",
                "updated_at",
            },
        )

    def test_can_run_at_every_start(self) -> None:
        create_schema(self.connection)
        create_schema(self.connection)

        self.assertIn("id", self.columns_of("instances"))

    def test_an_instance_needs_an_existing_environment(self) -> None:
        create_schema(self.connection)

        with self.assertRaises(psycopg.errors.ForeignKeyViolation):
            self.connection.execute(
                "INSERT INTO instances"
                " (id, environment_id, name, repository_url, port, status)"
                " VALUES (%s, %s, %s, %s, %s, %s)",
                ("instance-1", "missing", "demo", "https://example.com", 8000, "QUEUED"),
            )

    def test_adds_the_new_columns_to_an_existing_instances_table(self) -> None:
        self.connection.execute(
            "CREATE TABLE projects (id TEXT PRIMARY KEY, name TEXT NOT NULL,"
            " created_at TIMESTAMPTZ NOT NULL DEFAULT now(),"
            " updated_at TIMESTAMPTZ NOT NULL DEFAULT now())"
        )
        self.connection.execute(
            "CREATE TABLE instances (id TEXT PRIMARY KEY, name TEXT NOT NULL,"
            " created_at TIMESTAMPTZ NOT NULL DEFAULT now())"
        )

        create_schema(self.connection)

        self.assertLessEqual({"namespace", "failed_step"}, self.columns_of("instances"))
