from fastapi import FastAPI

from api.routes.projects import create_projects_router
from application.project_service import ProjectService
from infrastructure.build.service import BuildService
from infrastructure.deployment import DeploymentService

app = FastAPI(title="Minikube POC")
app.include_router(
    create_projects_router(
        ProjectService(
            builder=BuildService(),
            deployer=DeploymentService(),
        )
    )
)


@app.get("/")
async def root() -> dict[str, str]:
    return {"message": "Minikube POC API"}
