import os
import unittest
from dataclasses import replace

import psycopg
from psycopg_pool import ConnectionPool

from infrastructure.persistence.postgres import (
    PostgresInstanceRepository,
    create_schema,
)
from shared import Instance, InstanceStatus

TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL")
INSTANCE_ID = "a1b2c3d4e5f6478899aabbccddeeff00"
ENVIRONMENT_ID = "environment-main"


def make_instance(**changes: object) -> Instance:
    instance = Instance(
        id=INSTANCE_ID,
        name="demo",
        repository_url="https://example.com/demo.git",
        port=8000,
        environment_id=ENVIRONMENT_ID,
    )
    return replace(instance, **changes)


@unittest.skipUnless(TEST_DATABASE_URL, "TEST_DATABASE_URL is not set")
class PostgresInstanceRepositoryTests(unittest.TestCase):
    def setUp(self) -> None:
        with psycopg.connect(TEST_DATABASE_URL, autocommit=True) as connection:
            connection.execute("DROP TABLE IF EXISTS instances, environments, projects")
            create_schema(connection)
            connection.execute("INSERT INTO projects (id, name) VALUES ('default', 'default')")
            connection.execute(
                "INSERT INTO environments (id, project_id, name) VALUES (%s, 'default', 'main')",
                (ENVIRONMENT_ID,),
            )
        self.pool = ConnectionPool(TEST_DATABASE_URL, min_size=1, max_size=2)
        self.repository = PostgresInstanceRepository(self.pool)

    def tearDown(self) -> None:
        self.pool.close()

    def timestamps_of(self, instance_id: str) -> tuple:
        with psycopg.connect(TEST_DATABASE_URL) as connection:
            return connection.execute(
                "SELECT created_at, updated_at FROM instances WHERE id = %s",
                (instance_id,),
            ).fetchone()

    def test_list_by_status_returns_only_matching_instances(self) -> None:
        self.repository.save(make_instance(id="b" * 32, status=InstanceStatus.BUILDING))
        self.repository.save(make_instance(id="c" * 32, status=InstanceStatus.READY))
        self.repository.save(make_instance())

        found = self.repository.list_by_status([InstanceStatus.BUILDING, InstanceStatus.QUEUED])

        self.assertEqual({instance.id for instance in found}, {"b" * 32, INSTANCE_ID})

    def test_get_returns_none_for_unknown_id(self) -> None:
        self.assertIsNone(self.repository.get(INSTANCE_ID))

    def test_get_returns_every_saved_field(self) -> None:
        instance = make_instance(
            status=InstanceStatus.FAILED,
            url="http://localhost:49152",
            image=f"orbit-project:{INSTANCE_ID}",
            error="docker build failed",
            namespace="demo-a1b2c3d4",
            failed_step=InstanceStatus.DEPLOYING,
        )

        self.repository.save(instance)

        self.assertEqual(self.repository.get(INSTANCE_ID), instance)

    def test_created_at_is_read_back_in_utc(self) -> None:
        paris_pool = ConnectionPool(
            TEST_DATABASE_URL,
            min_size=1,
            max_size=1,
            kwargs={"options": "-c timezone=Europe/Paris"},
            open=True,
        )
        self.addCleanup(paris_pool.close)
        repository = PostgresInstanceRepository(paris_pool)
        repository.save(make_instance())

        created_at = repository.get(INSTANCE_ID).created_at

        self.assertEqual(created_at.utcoffset().total_seconds(), 0)

    def test_saving_again_updates_the_instance(self) -> None:
        instance = make_instance()
        self.repository.save(instance)

        instance.status = InstanceStatus.READY
        instance.url = "http://localhost:49152"
        self.repository.save(instance)

        self.assertEqual(self.repository.get(INSTANCE_ID), instance)

    def test_changes_are_visible_only_after_save(self) -> None:
        instance = make_instance()
        self.repository.save(instance)

        instance.status = InstanceStatus.BUILDING

        self.assertEqual(self.repository.get(INSTANCE_ID).status, InstanceStatus.QUEUED)

    def test_every_status_can_be_stored(self) -> None:
        for status in InstanceStatus:
            with self.subTest(status=status):
                instance = make_instance(status=status)

                self.repository.save(instance)

                self.assertEqual(self.repository.get(INSTANCE_ID).status, status)

    def test_save_keeps_created_at_and_moves_updated_at(self) -> None:
        instance = make_instance()
        self.repository.save(instance)
        created_before, updated_before = self.timestamps_of(INSTANCE_ID)

        instance.status = InstanceStatus.BUILDING
        self.repository.save(instance)
        created_after, updated_after = self.timestamps_of(INSTANCE_ID)

        self.assertEqual(created_after, created_before)
        self.assertGreater(updated_after, updated_before)

    def test_saved_instance_survives_a_restart(self) -> None:
        instance = make_instance(status=InstanceStatus.READY)
        self.repository.save(instance)

        # Simulate an API restart: every connection is closed, then a new pool
        # and a new repository are created from the configuration.
        self.pool.close()
        self.pool = ConnectionPool(TEST_DATABASE_URL, min_size=1, max_size=2)
        restarted = PostgresInstanceRepository(self.pool)

        self.assertEqual(restarted.get(INSTANCE_ID), instance)


if __name__ == "__main__":
    unittest.main()
