import re
from typing import Protocol
from uuid import uuid4

from shared import (
    BuildError,
    BuildResult,
    DeploymentError,
    DeploymentResult,
    Environment,
    Instance,
    InstanceNotFoundError,
    InstanceStatus,
    Project,
)


_URL_CREDENTIALS = re.compile(
    r"(?P<scheme>[a-zA-Z][a-zA-Z0-9+.-]*://)[^/\s@]+@"
)


class InstanceBuilder(Protocol):
    def build(self, instance: Instance) -> BuildResult: ...


class InstanceDeployer(Protocol):
    def apply(self, instance: Instance, build_result: BuildResult) -> None: ...

    def wait_until_ready(self, instance: Instance) -> DeploymentResult: ...


class InstanceRepository(Protocol):
    def get(self, instance_id: str) -> Instance | None: ...

    def save(self, instance: Instance) -> None: ...


class InstanceService:
    def __init__(
        self,
        builder: InstanceBuilder,
        deployer: InstanceDeployer,
        repository: InstanceRepository,
    ) -> None:
        self._builder = builder
        self._deployer = deployer
        self._repository = repository
        self.default_project = Project(id="default", name="default")
        self.default_environment: Environment = next(
            environment
            for environment in self.default_project.environments
            if environment.name == "main"
        )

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
        self.default_environment.instances.append(instance)
        self._repository.save(instance)
        try:
            self._set_status(instance, InstanceStatus.BUILDING)
            build_result = self._builder.build(instance)
            instance.image = build_result.image
            self._set_status(instance, InstanceStatus.DEPLOYING)
            self._deployer.apply(instance, build_result)
            self._set_status(instance, InstanceStatus.STARTING)
            deployment_result = self._deployer.wait_until_ready(instance)
            instance.url = deployment_result.url
            self._set_status(instance, InstanceStatus.READY)
        except (BuildError, DeploymentError) as exc:
            instance.error = _redact_secrets(str(exc))
            self._set_status(instance, InstanceStatus.FAILED)
            raise

        return instance

    def get_instance(self, instance_id: str) -> Instance:
        instance = self._repository.get(instance_id)
        if instance is None:
            raise InstanceNotFoundError(instance_id)
        return instance

    def _set_status(self, instance: Instance, status: InstanceStatus) -> None:
        instance.status = status
        self._repository.save(instance)


def _redact_secrets(message: str) -> str:
    return _URL_CREDENTIALS.sub(r"\g<scheme>***@", message)
