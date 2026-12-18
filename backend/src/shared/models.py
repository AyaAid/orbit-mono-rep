from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from uuid import uuid4

MAIN_ENVIRONMENT_NAME = "main"


class InstanceStatus(str, Enum):
    QUEUED = "QUEUED"
    BUILDING = "BUILDING"
    DEPLOYING = "DEPLOYING"
    STARTING = "STARTING"
    READY = "READY"
    FAILED = "FAILED"


@dataclass
class Project:
    id: str
    name: str
    environments: list[Environment] = field(default_factory=list)

    @classmethod
    def create(cls, name: str, project_id: str | None = None) -> Project:
        project_id = project_id or uuid4().hex
        main = Environment(
            id=uuid4().hex,
            name=MAIN_ENVIRONMENT_NAME,
            project_id=project_id,
        )
        return cls(id=project_id, name=name, environments=[main])

    @property
    def main_environment(self) -> Environment:
        for environment in self.environments:
            if environment.name == MAIN_ENVIRONMENT_NAME:
                return environment

        raise LookupError(f"Project {self.id} has no main environment")


@dataclass
class Environment:
    id: str
    name: str
    project_id: str
    instances: list[Instance] = field(default_factory=list)


@dataclass
class Instance:
    id: str
    name: str
    repository_url: str
    port: int
    environment_id: str
    status: InstanceStatus = InstanceStatus.QUEUED
    url: str | None = None
    image: str | None = None
    error: str | None = None
    namespace: str | None = None
    failed_step: InstanceStatus | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))


@dataclass(frozen=True)
class BuildResult:
    image: str


@dataclass(frozen=True)
class DeploymentResult:
    namespace: str
    url: str
