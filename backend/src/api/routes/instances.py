from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, status

from api.schemas.instances import CreateInstanceRequest, InstanceResponse
from application.instance_service import InstanceService
from shared import BuildError, DeploymentError, InstanceNotFoundError


InstanceId = Annotated[str, Path(pattern=r"^[0-9a-f]{32}$")]


def create_instances_router(instance_service: InstanceService) -> APIRouter:
    router = APIRouter()

    @router.post(
        "/instances",
        response_model=InstanceResponse,
        status_code=status.HTTP_201_CREATED,
    )
    @router.post(
        "/projects",
        response_model=InstanceResponse,
        status_code=status.HTTP_201_CREATED,
        deprecated=True,
    )
    def create_instance_endpoint(
        request: CreateInstanceRequest,
    ) -> InstanceResponse:
        try:
            instance = instance_service.create_instance(
                name=request.name,
                repository_url=request.repository_url,
                port=request.port,
            )
        except (BuildError, DeploymentError) as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=str(exc),
            ) from exc

        return InstanceResponse.from_instance(
            instance,
            project_id=instance_service.project_id_of(instance),
        )

    @router.get(
        "/instances/{instance_id}",
        response_model=InstanceResponse,
        responses={status.HTTP_404_NOT_FOUND: {"description": "Instance not found"}},
    )
    @router.get(
        "/projects/{instance_id}",
        response_model=InstanceResponse,
        responses={status.HTTP_404_NOT_FOUND: {"description": "Instance not found"}},
        deprecated=True,
    )
    def get_instance_endpoint(instance_id: InstanceId) -> InstanceResponse:
        try:
            instance = instance_service.get_instance(instance_id)
        except InstanceNotFoundError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(exc),
            ) from exc

        return InstanceResponse.from_instance(
            instance,
            project_id=instance_service.project_id_of(instance),
        )

    return router
