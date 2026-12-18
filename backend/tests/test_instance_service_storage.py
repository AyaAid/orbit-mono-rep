import unittest
from dataclasses import replace

from application.instance_service import InstanceService
from infrastructure.persistence import (
    InMemoryInstanceRepository,
    InMemoryProjectRepository,
)
from shared import (
    BuildError,
    BuildResult,
    DeploymentResult,
    Instance,
    InstanceNotFoundError,
    InstanceStatus,
)

INSTANCE_ID = "a1b2c3d4e5f6478899aabbccddeeff00"


class FakeBuilder:
    def build(self, instance: Instance) -> BuildResult:
        return BuildResult(image=f"orbit-project:{instance.id}")


class FailingBuilder:
    def build(self, instance: Instance) -> BuildResult:
        raise BuildError("docker build failed")


class LeakingBuilder:
    def __init__(self, message: str) -> None:
        self._message = message

    def build(self, instance: Instance) -> BuildResult:
        raise BuildError(self._message)


class FakeDeployer:
    def namespace_of(self, instance: Instance) -> str:
        return "demo-abc12345"

    def apply(self, instance: Instance, build_result: BuildResult) -> None:
        return None

    def wait_until_ready(self, instance: Instance) -> DeploymentResult:
        return DeploymentResult(namespace="demo-abc12345", url="http://localhost:49152")


class RecordingRepository(InMemoryInstanceRepository):
    def __init__(self) -> None:
        super().__init__()
        self.saved: list[Instance] = []

    def save(self, instance: Instance) -> None:
        self.saved.append(replace(instance))
        super().save(instance)


class InstanceServiceStorageTests(unittest.TestCase):
    def test_run_instance_saves_every_status(self) -> None:
        repository = RecordingRepository()
        service = InstanceService(
            FakeBuilder(),
            FakeDeployer(),
            repository,
            projects=InMemoryProjectRepository(),
        )

        instance = service.create_instance(
            name="demo",
            repository_url="https://example.com/demo.git",
            port=8000,
        )
        service.run_instance(instance.id)

        self.assertEqual(
            [saved.status for saved in repository.saved],
            [
                InstanceStatus.QUEUED,
                InstanceStatus.BUILDING,
                InstanceStatus.DEPLOYING,
                InstanceStatus.STARTING,
                InstanceStatus.READY,
            ],
        )
        self.assertEqual(repository.get(instance.id).status, InstanceStatus.READY)

    def test_failed_instance_is_saved_with_its_error(self) -> None:
        repository = RecordingRepository()
        service = InstanceService(
            FailingBuilder(),
            FakeDeployer(),
            repository,
            projects=InMemoryProjectRepository(),
        )

        instance = service.create_instance(
            name="demo",
            repository_url="https://example.com/demo.git",
            port=8000,
        )
        service.run_instance(instance.id)

        stored = repository.get(repository.saved[-1].id)
        self.assertEqual(stored.status, InstanceStatus.FAILED)
        self.assertEqual(stored.error, "docker build failed")
        self.assertIsNone(stored.url)
        self.assertIsNone(stored.image)

    def test_get_instance_returns_stored_instance(self) -> None:
        repository = InMemoryInstanceRepository()
        repository.save(
            Instance(
                id=INSTANCE_ID,
                name="demo",
                repository_url="https://example.com/demo.git",
                port=8000,
                environment_id="main",
            )
        )
        service = InstanceService(
            FakeBuilder(),
            FakeDeployer(),
            repository,
            projects=InMemoryProjectRepository(),
        )

        self.assertEqual(service.get_instance(INSTANCE_ID).name, "demo")

    def test_get_instance_raises_not_found_for_unknown_id(self) -> None:
        service = InstanceService(
            FakeBuilder(),
            FakeDeployer(),
            InMemoryInstanceRepository(),
            projects=InMemoryProjectRepository(),
        )

        with self.assertRaises(InstanceNotFoundError) as context:
            service.get_instance(INSTANCE_ID)

        self.assertEqual(str(context.exception), f"Instance {INSTANCE_ID} not found")

    def test_failed_instance_error_hides_url_credentials(self) -> None:
        cases = {
            "git clone https://user:s3cr3t-token@example.com/demo.git failed": "git clone https://***@example.com/demo.git failed",
            "DATABASE_URL=postgresql://app:password@postgres:5432/app": "DATABASE_URL=postgresql://***@postgres:5432/app",
            "git clone https://example.com/demo.git failed": "git clone https://example.com/demo.git failed",
        }
        for message, expected in cases.items():
            with self.subTest(message=message):
                repository = RecordingRepository()
                service = InstanceService(
                    LeakingBuilder(message),
                    FakeDeployer(),
                    repository,
                    projects=InMemoryProjectRepository(),
                )

                instance = service.create_instance(
                    name="demo",
                    repository_url="https://example.com/demo.git",
                    port=8000,
                )
                service.run_instance(instance.id)

                stored = repository.get(repository.saved[-1].id)
                self.assertEqual(stored.error, expected)
