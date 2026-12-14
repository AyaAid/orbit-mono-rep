from dataclasses import dataclass
from enum import Enum


class ProjectStatus(str, Enum):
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
    repository_url: str
    port: int
    status: ProjectStatus = ProjectStatus.QUEUED
    url: str | None = None
    image: str | None = None
    error: str | None = None


@dataclass(frozen=True)
class BuildResult:
    image: str


@dataclass(frozen=True)
class DeploymentResult:
    url: str
