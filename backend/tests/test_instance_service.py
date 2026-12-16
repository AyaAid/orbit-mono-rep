import unittest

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
    InstanceStatus,
)


class InstanceServiceTests(unittest.TestCase):
    def test_create_instance_runs_build_and_deployment_lifecycle(self) -> None:
        statuses: list[InstanceStatus] = []

        class Builder:
            def build(self, instance: Instance) -> BuildResult:
                statuses.append(instance.status)
                return BuildResult(image="orbit-project:test")

        class Deployer:
            def apply(self, instance: Instance, build_result: BuildResult) -> None:
                if instance.status is not InstanceStatus.DEPLOYING:
                    raise AssertionError("instance must be DEPLOYING before apply")
                if build_result.image != "orbit-project:test":
                    raise AssertionError("apply must receive the built image")
                statuses.append(instance.status)

            def wait_until_ready(self, instance: Instance) -> DeploymentResult:
                if instance.status is not InstanceStatus.STARTING:
                    raise AssertionError("instance must be STARTING before readiness")
                statuses.append(instance.status)
                return DeploymentResult(
                    namespace="demo-abc12345",
                    url="http://localhost:8000",
                )

        repository = InMemoryInstanceRepository()
        service = InstanceService(
            Builder(),
            Deployer(),
            repository,
            projects=InMemoryProjectRepository(),
        )
        
        instance = service.create_instance(
            name="demo",
            repository_url="https://example.com/demo.git",
            port=8000,
        )

        self.assertEqual(
            statuses,
            [
                InstanceStatus.BUILDING,
                InstanceStatus.DEPLOYING,
                InstanceStatus.STARTING,
            ],
        )
        self.assertEqual(instance.status, InstanceStatus.READY)
        self.assertEqual(instance.image, "orbit-project:test")
        self.assertEqual(instance.url, "http://localhost:8000")
        self.assertEqual(instance.environment_id, service.default_environment.id)
        self.assertEqual(
            service.default_project.environments,
            [service.default_environment],
        )
        self.assertEqual(service.default_environment.name, "main")
        self.assertEqual(repository.get(instance.id), instance)

    def test_build_failure_marks_instance_failed_and_propagates(self) -> None:
        repository = InMemoryInstanceRepository()

        built_ids: list[str] = []

        class Builder:
            def build(self, instance: Instance) -> BuildResult:
                built_ids.append(instance.id)
                raise BuildError("docker build failed")

        class Deployer:
            def apply(self, instance: Instance, build_result: BuildResult) -> None:
                raise AssertionError("unexpected deployment")

            def wait_until_ready(self, instance: Instance) -> DeploymentResult:
                raise AssertionError("unexpected readiness wait")

        service = InstanceService(
            Builder(),
            Deployer(),
            repository,
            projects=InMemoryProjectRepository(),
        )
        with self.assertRaisesRegex(BuildError, "docker build failed"):
            service.create_instance("demo", "https://example.com/demo.git", 8000)

        failed_instance = repository.get(built_ids[0])
        self.assertIsNotNone(failed_instance)
        self.assertEqual(failed_instance.status, InstanceStatus.FAILED)
        self.assertEqual(failed_instance.error, "docker build failed")

    def test_multiple_instances_share_default_project_main_environment(self) -> None:
        class Builder:
            def build(self, instance: Instance) -> BuildResult:
                return BuildResult(image="orbit-project:test")

        class Deployer:
            def apply(self, instance: Instance, build_result: BuildResult) -> None:
                return None

            def wait_until_ready(self, instance: Instance) -> DeploymentResult:
                return DeploymentResult(
                    namespace="demo-abc12345",
                    url="http://localhost:8000",
                )

        service = InstanceService(
            Builder(),
            Deployer(),
            InMemoryInstanceRepository(),
            projects=InMemoryProjectRepository(),
        )
        first = service.create_instance("first", "repo", 8000)
        second = service.create_instance("second", "repo", 8000)

        self.assertEqual(service.default_project.id, "default")
        self.assertEqual(service.default_environment.name, "main")
        self.assertEqual(first.environment_id,
        service.default_environment.id)
        self.assertEqual(second.environment_id, service.default_environment.id)
        self.assertEqual(service.default_environment.instances, [])