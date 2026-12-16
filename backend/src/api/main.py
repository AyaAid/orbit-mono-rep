from contextlib import asynccontextmanager

from fastapi import FastAPI
from psycopg_pool import ConnectionPool, PoolTimeout

from api.routes.instances import create_instances_router
from api.settings import ConfigurationError, Settings, load_settings
from application.instance_service import InstanceService
from infrastructure.build.service import BuildService
from infrastructure.deployment import DeploymentService
from infrastructure.persistence.postgres import (
    PostgresInstanceRepository,
    PostgresProjectRepository,
    create_schema,
)

DATABASE_TIMEOUT_SECONDS = 10.0


def open_database(
    database_url: str,
    timeout: float = DATABASE_TIMEOUT_SECONDS,
) -> ConnectionPool:
    """Opens the connection pool and creates the tables."""
    pool = ConnectionPool(database_url, min_size=1, max_size=10, open=True)
    try:
        pool.wait(timeout=timeout)
    except PoolTimeout:
        pool.close()
        raise ConfigurationError(
            f"Cannot connect to PostgreSQL within {timeout:g} s. "
            "Check that the database is running "
            "(docker compose -f infra/docker-compose.yml up -d) "
            "and that DATABASE_URL is correct."
        ) from None

    with pool.connection() as connection:
        create_schema(connection)
    return pool


def create_app(settings: Settings | None = None) -> FastAPI:
    """Builds the API. Called by uvicorn at startup, never at import."""
    settings = settings or load_settings()
    pool = open_database(settings.database_url)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        yield
        pool.close()

    instance_service = InstanceService(
        builder=BuildService(),
        deployer=DeploymentService(),
        repository=PostgresInstanceRepository(pool),
        projects=PostgresProjectRepository(pool),
    )
    instance_service.fail_interrupted_instances()

    app = FastAPI(title="Orbit API", lifespan=lifespan)
    app.include_router(create_instances_router(instance_service))

    @app.get("/")
    async def root() -> dict[str, str]:
        return {"message": "Orbit API"}

    return app
