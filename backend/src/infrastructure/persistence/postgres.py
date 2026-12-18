from collections.abc import Iterable
from datetime import UTC

import psycopg
from psycopg_pool import ConnectionPool

from shared import Environment, Instance, InstanceStatus, Project

SCHEMA_STATEMENTS = (
    """
    CREATE TABLE IF NOT EXISTS projects (
        id         TEXT PRIMARY KEY,
        name       TEXT NOT NULL,
        created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
        updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS environments (
        id         TEXT PRIMARY KEY,
        project_id TEXT NOT NULL REFERENCES projects (id),
        name       TEXT NOT NULL,
        created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
        updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
        UNIQUE (project_id, name)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS instances (
        id             TEXT PRIMARY KEY,
        environment_id TEXT NOT NULL REFERENCES environments (id),
        name           TEXT NOT NULL,
        repository_url TEXT NOT NULL,
        port           INTEGER NOT NULL CHECK (port BETWEEN 1 AND 65535),
        status         TEXT NOT NULL CHECK (
            status IN ('QUEUED', 'BUILDING', 'DEPLOYING', 'STARTING', 'READY', 'FAILED')
        ),
        url            TEXT,
        image          TEXT,
        error          TEXT,
        created_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
        updated_at     TIMESTAMPTZ NOT NULL DEFAULT now()
    )
    """,
    "ALTER TABLE instances ADD COLUMN IF NOT EXISTS namespace TEXT",
    "ALTER TABLE instances ADD COLUMN IF NOT EXISTS failed_step TEXT",
)


def create_schema(connection: psycopg.Connection) -> None:
    with connection.transaction():
        for statement in SCHEMA_STATEMENTS:
            connection.execute(statement)


INSTANCE_COLUMNS = (
    "id, name, repository_url, port, environment_id, status, url, image, error, "
    "namespace, failed_step, created_at"
)


def _instance_from_row(row: tuple) -> Instance:
    (
        id_,
        name,
        repository_url,
        port,
        environment_id,
        status,
        url,
        image,
        error,
        namespace,
        failed_step,
        created_at,
    ) = row
    return Instance(
        id=id_,
        name=name,
        repository_url=repository_url,
        port=port,
        environment_id=environment_id,
        status=InstanceStatus(status),
        url=url,
        image=image,
        error=error,
        namespace=namespace,
        failed_step=InstanceStatus(failed_step) if failed_step else None,
        created_at=created_at.astimezone(UTC),
    )


class PostgresInstanceRepository:
    def __init__(self, pool: ConnectionPool) -> None:
        self._pool = pool

    def get(self, instance_id: str) -> Instance | None:
        with self._pool.connection() as connection:
            row = connection.execute(
                f"SELECT {INSTANCE_COLUMNS} FROM instances WHERE id = %s",
                (instance_id,),
            ).fetchone()
        return _instance_from_row(row) if row is not None else None

    def list_by_status(self, statuses: Iterable[InstanceStatus]) -> list[Instance]:
        with self._pool.connection() as connection:
            rows = connection.execute(
                f"SELECT {INSTANCE_COLUMNS} FROM instances WHERE status = ANY(%s)",
                ([status.value for status in statuses],),
            ).fetchall()
        return [_instance_from_row(row) for row in rows]

    def save(self, instance: Instance) -> None:
        with self._pool.connection() as connection:
            connection.execute(
                """
                INSERT INTO instances (
                    id, environment_id, name, repository_url, port,
                    status, url, image, error, namespace, failed_step, created_at
                )
                VALUES (
                %(id)s, %(environment_id)s, %(name)s, %(repository_url)s,
                %(port)s, %(status)s, %(url)s, %(image)s, %(error)s,
                %(namespace)s, %(failed_step)s, %(created_at)s
                )
                ON CONFLICT (id) DO UPDATE SET
                    environment_id = EXCLUDED.environment_id,
                    name = EXCLUDED.name,
                    repository_url = EXCLUDED.repository_url,
                    port = EXCLUDED.port,
                    status = EXCLUDED.status,
                    url = EXCLUDED.url,
                    image = EXCLUDED.image,
                    error = EXCLUDED.error,
                    namespace = EXCLUDED.namespace,
                    failed_step = EXCLUDED.failed_step,
                    updated_at = now()
                """,
                {
                    "id": instance.id,
                    "environment_id": instance.environment_id,
                    "name": instance.name,
                    "repository_url": instance.repository_url,
                    "port": instance.port,
                    "status": instance.status.value,
                    "url": instance.url,
                    "image": instance.image,
                    "error": instance.error,
                    "namespace": instance.namespace,
                    "failed_step": instance.failed_step.value if instance.failed_step else None,
                    "created_at": instance.created_at,
                },
            )


class PostgresProjectRepository:
    def __init__(self, pool: ConnectionPool) -> None:
        self._pool = pool

    def get(self, project_id: str) -> Project | None:
        with self._pool.connection() as connection:
            return _load_project(connection, project_id)

    def get_by_environment(self, environment_id: str) -> Project | None:
        with self._pool.connection() as connection:
            row = connection.execute(
                "SELECT project_id FROM environments WHERE id = %s",
                (environment_id,),
            ).fetchone()
            if row is None:
                return None
            return _load_project(connection, row[0])

    def save(self, project: Project) -> None:
        with self._pool.connection() as connection:
            connection.execute(
                """
                INSERT INTO projects (id, name)
                VALUES (%s, %s)
                ON CONFLICT (id) DO UPDATE SET
                    name = EXCLUDED.name,
                    updated_at = now()
                """,
                (project.id, project.name),
            )
            for environment in project.environments:
                connection.execute(
                    """
                    INSERT INTO environments (id, project_id, name)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (id) DO UPDATE SET
                        name = EXCLUDED.name,
                        updated_at = now()
                    """,
                    (environment.id, environment.project_id, environment.name),
                )


def _load_project(connection: psycopg.Connection, project_id: str) -> Project | None:
    row = connection.execute(
        "SELECT id, name FROM projects WHERE id = %s",
        (project_id,),
    ).fetchone()
    if row is None:
        return None

    environments = [
        Environment(id=environment_id, name=name, project_id=owner_id)
        for environment_id, owner_id, name in connection.execute(
            "SELECT id, project_id, name FROM environments WHERE project_id = %s ORDER BY name",
            (project_id,),
        )
    ]
    return Project(id=row[0], name=row[1], environments=environments)
