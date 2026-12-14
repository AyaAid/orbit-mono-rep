from fastapi import APIRouter, HTTPException, status

from api.schemas.projects import CreateProjectRequest, ProjectResponse
from application.project_service import ProjectService
from shared import BuildError, DeploymentError


def create_projects_router(project_service: ProjectService) -> APIRouter:
    router = APIRouter()

    @router.post(
        "/projects",
        response_model=ProjectResponse,
        status_code=status.HTTP_201_CREATED,
    )
    def create_project_endpoint(
        request: CreateProjectRequest,
    ) -> ProjectResponse:
        try:
            project = project_service.create_project(
                name=request.name,
                repository_url=request.repository_url,
                port=request.port,
            )
        except (BuildError, DeploymentError) as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=str(exc),
            ) from exc

        if project.url is None or project.image is None:
            raise RuntimeError("A completed project must have a URL and image.")

        return ProjectResponse(
            id=project.id,
            name=project.name,
            repository_url=project.repository_url,
            status=project.status,
            url=project.url,
            image=project.image,
        )

    return router
