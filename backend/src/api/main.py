from fastapi import FastAPI

from api.routes.instances import create_instances_router
from application.instance_service import InstanceService
from infrastructure.build.service import BuildService
from infrastructure.deployment import DeploymentService
from infrastructure.persistence import InMemoryInstanceRepository

app = FastAPI(title="Orbit API")
app.include_router(
    create_instances_router(
        InstanceService(
            builder=BuildService(),
            deployer=DeploymentService(),
            repository=InMemoryInstanceRepository(),
        )
    )
)


@app.get("/")
async def root() -> dict[str, str]:
    return {"message": "Orbit API"}
