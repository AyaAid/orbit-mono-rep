from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from uuid import uuid4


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

    def __post_init__(self) -> None:
        if not any(environment.name == "main" for environment in self.environments):
            self.environments.append(
                Environment(
                    id=uuid4().hex,
                    name="main",
                    project_id=self.id,
                )
            )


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


@dataclass(frozen=True)
class BuildResult:
    image: str


@dataclass(frozen=True)
class DeploymentResult:
    namespace: str
    url: str
