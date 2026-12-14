from contextlib import asynccontextmanager

from fastapi import FastAPI
from psycopg_pool import ConnectionPool

from api.routes.instances import create_instances_router
from api.settings import load_settings
from application.instance_service import InstanceService
from infrastructure.build.service import BuildService
from infrastructure.deployment import DeploymentService
from infrastructure.persistence.postgres import (
    PostgresInstanceRepository,
    PostgresProjectRepository,
    create_schema,
)

settings = load_settings()

pool = ConnectionPool(settings.database_url, min_size=1, max_size=10, open=True)
pool.wait(timeout=10)

with pool.connection() as connection:
    create_schema(connection)


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    pool.close()


app = FastAPI(title="Orbit API", lifespan=lifespan)
app.include_router(
    create_instances_router(
        InstanceService(
            builder=BuildService(),
            deployer=DeploymentService(),
            repository=PostgresInstanceRepository(pool),
            projects=PostgresProjectRepository(pool),
        )
    )
)


@app.get("/")
async def root() -> dict[str, str]:
    return {"message": "Orbit API"}