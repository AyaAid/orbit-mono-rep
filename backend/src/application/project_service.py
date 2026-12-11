from typing import Protocol
from uuid import uuid4

from shared import (
    BuildError,
    BuildResult,
    DeploymentError,
    DeploymentResult,
    Project,
    ProjectStatus,
)


class ProjectBuilder(Protocol):
    def build(self, project: Project) -> BuildResult: ...


class ProjectDeployer(Protocol):
    def apply(self, project: Project, build_result: BuildResult) -> None: ...

    def wait_until_ready(self, project: Project) -> DeploymentResult: ...


class ProjectService:
    def __init__(
        self,
        builder: ProjectBuilder,
        deployer: ProjectDeployer,
    ) -> None:
        self._builder = builder
        self._deployer = deployer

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
        try:
            project.status = ProjectStatus.BUILDING
            build_result = self._builder.build(project)
            project.image = build_result.image
            project.status = ProjectStatus.DEPLOYING
            self._deployer.apply(project, build_result)
            project.status = ProjectStatus.STARTING
            deployment_result = self._deployer.wait_until_ready(project)
            project.url = deployment_result.url
            project.status = ProjectStatus.READY
        except (BuildError, DeploymentError):
            project.status = ProjectStatus.FAILED
            raise

        return project
