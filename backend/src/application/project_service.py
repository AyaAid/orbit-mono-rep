from typing import Protocol
from uuid import uuid4

from domain.project import Project


class ProjectBuilder(Protocol):
    def build(self, repository_url: str, project_id: str) -> str: ...


class ProjectDeployer(Protocol):
    def deploy(
        self,
        project_id: str,
        image: str,
        name: str,
        port: int,
    ) -> str: ...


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
        project_id = uuid4().hex
        image = self._builder.build(repository_url, project_id)
        url = self._deployer.deploy(
            project_id=project_id,
            image=image,
            name=name,
            port=port,
        )
        return Project(
            id=project_id,
            name=name,
            repository_url=repository_url,
            url=url,
            image=image,
        )
