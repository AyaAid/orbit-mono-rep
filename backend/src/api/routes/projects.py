from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, status

from api.schemas.projects import CreateProjectRequest, ProjectResponse
from application.project_service import ProjectService
from shared import BuildError, DeploymentError, ProjectNotFoundError


ProjectId = Annotated[str, Path(pattern=r"^[0-9a-f]{32}$")]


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

        return ProjectResponse.from_project(project)

    @router.get(
        "/projects/{project_id}",
        response_model=ProjectResponse,
        responses={status.HTTP_404_NOT_FOUND: {"description": "Project not found"}},
    )
    def get_project_endpoint(project_id: ProjectId) -> ProjectResponse:
        try:
            project = project_service.get_project(project_id)
        except ProjectNotFoundError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(exc),
            ) from exc

        return ProjectResponse.from_project(project)

    return router
    




