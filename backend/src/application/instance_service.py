import logging
from collections.abc import Iterable
from typing import Protocol
from uuid import uuid4

from shared import (
    BuildError,
    BuildResult,
    DeploymentError,
    DeploymentResult,
    Instance,
    InstanceNotFoundError,
    InstanceStatus,
    Project,
    redact_secrets,
)


class InstanceBuilder(Protocol):
    def build(self, instance: Instance) -> BuildResult: ...


class InstanceDeployer(Protocol):
    def namespace_of(self, instance: Instance) -> str: ...

    def apply(self, instance: Instance, build_result: BuildResult) -> None: ...

    def wait_until_ready(self, instance: Instance) -> DeploymentResult: ...


class InstanceRepository(Protocol):
    def get(self, instance_id: str) -> Instance | None: ...

    def save(self, instance: Instance) -> None: ...

    def list_by_status(self, statuses: Iterable[InstanceStatus]) -> list[Instance]: ...


class ProjectRepository(Protocol):
    def get(self, project_id: str) -> Project | None: ...

    def save(self, project: Project) -> None: ...

    def get_by_environment(self, environment_id: str) -> Project | None: ...


DEFAULT_PROJECT_ID = "default"
INTERRUPTED_STATUSES = (
    InstanceStatus.BUILDING,
    InstanceStatus.DEPLOYING,
    InstanceStatus.STARTING,
)
INTERRUPTED_ERROR = "Interrupted by an API restart."
UNEXPECTED_ERROR = "Unexpected error during deployment."

logger = logging.getLogger(__name__)


class InstanceService:
    def __init__(
        self,
        builder: InstanceBuilder,
        deployer: InstanceDeployer,
        repository: InstanceRepository,
        *,
        projects: ProjectRepository,
    ) -> None:
        self._builder = builder
        self._deployer = deployer
        self._repository = repository
        self._projects = projects
        self.default_project = self._load_or_create_default_project()
        self.default_environment = self.default_project.main_environment

    def _load_or_create_default_project(self) -> Project:
        project = self._projects.get(DEFAULT_PROJECT_ID)
        if project is None:
            project = Project.create(name="default", project_id=DEFAULT_PROJECT_ID)
            self._projects.save(project)
        return project

    def project_id_of(self, instance: Instance) -> str:
        project = self._projects.get_by_environment(instance.environment_id)
        if project is None:
            raise LookupError(f"Environment {instance.environment_id} belongs to no project")
        return project.id

    def create_instance(
        self,
        name: str,
        repository_url: str,
        port: int,
    ) -> Instance:
        instance = Instance(
            id=uuid4().hex,
            name=name,
            repository_url=repository_url,
            port=port,
            environment_id=self.default_environment.id,
        )
        self._repository.save(instance)
        return instance

    def run_instance(self, instance_id: str) -> None:
        instance = self.get_instance(instance_id)
        try:
            self._set_status(instance, InstanceStatus.BUILDING)
            build_result = self._builder.build(instance)
            instance.image = build_result.image
            instance.namespace = self._deployer.namespace_of(instance)
            self._set_status(instance, InstanceStatus.DEPLOYING)
            self._deployer.apply(instance, build_result)
            self._set_status(instance, InstanceStatus.STARTING)
            deployment_result = self._deployer.wait_until_ready(instance)
            instance.url = deployment_result.url
            self._set_status(instance, InstanceStatus.READY)
        except (BuildError, DeploymentError) as exc:
            self._fail(instance, redact_secrets(str(exc)))
        except Exception:
            logger.exception("Unexpected error while running instance %s", instance.id)
            self._fail(instance, UNEXPECTED_ERROR)

    def fail_interrupted_instances(self) -> None:
        for instance in self._repository.list_by_status(INTERRUPTED_STATUSES):
            self._fail(instance, INTERRUPTED_ERROR)

    def get_instance(self, instance_id: str) -> Instance:
        instance = self._repository.get(instance_id)
        if instance is None:
            raise InstanceNotFoundError(instance_id)
        return instance

    def _set_status(self, instance: Instance, status: InstanceStatus) -> None:
        instance.status = status
        self._repository.save(instance)

    def _fail(self, instance: Instance, error: str) -> None:
        if instance.status in INTERRUPTED_STATUSES:
            instance.failed_step = instance.status
        instance.error = error
        self._set_status(instance, InstanceStatus.FAILED)
