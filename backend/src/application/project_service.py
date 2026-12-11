import re
from typing import Protocol
from uuid import uuid4

from shared import (
    BuildError,
    BuildResult,
    DeploymentError,
    DeploymentResult,
    Project,
    ProjectNotFoundError,
    ProjectStatus,
)


_URL_CREDENTIALS = re.compile(r"(?P<scheme>[a-zA-Z][a-zA-Z0-9+.-]*://)[^/\s@]+@")


class ProjectBuilder(Protocol):
    def build(self, project: Project) -> BuildResult: ...


class ProjectDeployer(Protocol):
    def apply(self, project: Project, build_result: BuildResult) -> None: ...

    def wait_until_ready(self, project: Project) -> DeploymentResult: ...


class ProjectRepository(Protocol):
    def get(self, project_id: str) -> Project | None: ...

    def save(self, project: Project) -> None: ...


class ProjectService:
    def __init__(
        self,
        builder: ProjectBuilder,
        deployer: ProjectDeployer,
        repository: ProjectRepository,
    ) -> None:
        self._builder = builder
        self._deployer = deployer
        self._repository = repository

    def create_project(
        self,
        name: str,
        repository_url: str,
        port: int,
    ) -> Project:
        project = Project(
            id=uuid4().hex,
            name=name,
            repository_url=repository_url,
            port=port,
        )
        self._repository.save(project)
        try:
            self._set_status(project, ProjectStatus.BUILDING)
            build_result = self._builder.build(project)
            project.image = build_result.image
            self._set_status(project, ProjectStatus.DEPLOYING)
            self._deployer.apply(project, build_result)
            self._set_status(project, ProjectStatus.STARTING)
            deployment_result = self._deployer.wait_until_ready(project)
            project.url = deployment_result.url
            self._set_status(project, ProjectStatus.READY)
        except (BuildError, DeploymentError) as exc:
            project.error = _redact_secrets(str(exc))
            self._set_status(project, ProjectStatus.FAILED)
            raise

        return project

    def get_project(self, project_id: str) -> Project:
        project = self._repository.get(project_id)
        if project is None:
            raise ProjectNotFoundError(project_id)
        return project

    def _set_status(self, project: Project, status: ProjectStatus) -> None:
        project.status = status
        self._repository.save(project)


def _redact_secrets(message: str) -> str:
    return _URL_CREDENTIALS.sub(r"\g<scheme>***@", message)