import unittest

from application.instance_service import InstanceService
from infrastructure.persistence import (
    InMemoryInstanceRepository,
    InMemoryProjectRepository,
)
from shared import (
    BuildError,
    BuildResult,
    DeploymentError,
    DeploymentResult,
    Instance,
    InstanceStatus,
)


class InstanceServiceTests(unittest.TestCase):
    def test_create_instance_only_queues_the_instance(self) -> None:
        class Builder:
            def build(self, instance: Instance) -> BuildResult:
                raise AssertionError("creation must not build")

        class Deployer:
            def namespace_of(self, instance: Instance) -> str:
                return "demo-abc12345"

            def apply(self, instance: Instance, build_result: BuildResult) -> None:
                raise AssertionError("creation must not deploy")

            def wait_until_ready(self, instance: Instance) -> DeploymentResult:
                raise AssertionError("creation must not wait for readiness")

        repository = InMemoryInstanceRepository()
        service = InstanceService(
            Builder(),
            Deployer(),
            repository,
            projects=InMemoryProjectRepository(),
        )

        instance = service.create_instance("demo", "https://example.com/demo.git", 8000)

        self.assertEqual(instance.status, InstanceStatus.QUEUED)
        self.assertEqual(repository.get(instance.id), instance)

    def test_run_instance_runs_build_and_deployment_lifecycle(self) -> None:
        statuses: list[InstanceStatus] = []

        class Builder:
            def build(self, instance: Instance) -> BuildResult:
                statuses.append(instance.status)
                return BuildResult(image="orbit-project:test")

        class Deployer:
            def namespace_of(self, instance: Instance) -> str:
                return "demo-abc12345"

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
        service.run_instance(instance.id)
        instance = repository.get(instance.id)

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
        self.assertEqual(instance.namespace, "demo-abc12345")
        self.assertIsNone(instance.failed_step)
        self.assertEqual(instance.environment_id, service.default_environment.id)
        self.assertEqual(
            service.default_project.environments,
            [service.default_environment],
        )
        self.assertEqual(service.default_environment.name, "main")
        self.assertEqual(repository.get(instance.id), instance)

    def test_build_failure_marks_instance_failed_without_raising(self) -> None:
        repository = InMemoryInstanceRepository()

        built_ids: list[str] = []

        class Builder:
            def build(self, instance: Instance) -> BuildResult:
                built_ids.append(instance.id)
                raise BuildError("docker build failed")

        class Deployer:
            def namespace_of(self, instance: Instance) -> str:
                return "demo-abc12345"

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
        instance = service.create_instance("demo", "https://example.com/demo.git", 8000)
        service.run_instance(instance.id)

        failed_instance = repository.get(built_ids[0])
        self.assertIsNotNone(failed_instance)
        self.assertEqual(failed_instance.status, InstanceStatus.FAILED)
        self.assertEqual(failed_instance.error, "docker build failed")
        self.assertEqual(failed_instance.failed_step, InstanceStatus.BUILDING)
        self.assertIsNone(failed_instance.namespace)

    def test_multiple_instances_share_default_project_main_environment(self) -> None:
        class Builder:
            def build(self, instance: Instance) -> BuildResult:
                return BuildResult(image="orbit-project:test")

        class Deployer:
            def namespace_of(self, instance: Instance) -> str:
                return "demo-abc12345"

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
        self.assertEqual(first.environment_id, service.default_environment.id)
        self.assertEqual(second.environment_id, service.default_environment.id)
        self.assertEqual(service.default_environment.instances, [])

    def test_deployment_failure_marks_instance_failed_with_redacted_error(self) -> None:
        class Builder:
            def build(self, instance: Instance) -> BuildResult:
                return BuildResult(image="orbit-project:test")

        class Deployer:
            def namespace_of(self, instance: Instance) -> str:
                return "demo-abc12345"

            def apply(self, instance: Instance, build_result: BuildResult) -> None:
                raise DeploymentError("pull https://user:s3cr3t@example.com/demo.git failed")

            def wait_until_ready(self, instance: Instance) -> DeploymentResult:
                raise AssertionError("unexpected readiness wait")

        repository = InMemoryInstanceRepository()
        service = InstanceService(
            Builder(), Deployer(), repository, projects=InMemoryProjectRepository()
        )
        instance = service.create_instance("demo", "repo", 8000)
        service.run_instance(instance.id)

        failed = repository.get(instance.id)
        self.assertEqual(failed.status, InstanceStatus.FAILED)
        self.assertNotIn("s3cr3t", failed.error)
        self.assertEqual(failed.failed_step, InstanceStatus.DEPLOYING)
        self.assertEqual(failed.namespace, "demo-abc12345")

    def test_unexpected_exception_marks_instance_failed(self) -> None:
        class Builder:
            def build(self, instance: Instance) -> BuildResult:
                raise RuntimeError("boom with internal details")

        class Deployer:
            def namespace_of(self, instance: Instance) -> str:
                return "demo-abc12345"

            def apply(self, instance: Instance, build_result: BuildResult) -> None:
                raise AssertionError("unexpected deployment")

            def wait_until_ready(self, instance: Instance) -> DeploymentResult:
                raise AssertionError("unexpected readiness wait")

        repository = InMemoryInstanceRepository()
        service = InstanceService(
            Builder(), Deployer(), repository, projects=InMemoryProjectRepository()
        )
        instance = service.create_instance("demo", "repo", 8000)
        with self.assertLogs("application.instance_service", level="ERROR"):
            service.run_instance(instance.id)

        failed = repository.get(instance.id)
        self.assertEqual(failed.status, InstanceStatus.FAILED)
        self.assertEqual(failed.error, "Unexpected error during deployment.")
        self.assertEqual(failed.failed_step, InstanceStatus.BUILDING)

    def test_readiness_failure_records_the_starting_step(self) -> None:
        class Builder:
            def build(self, instance: Instance) -> BuildResult:
                return BuildResult(image="orbit-project:test")

        class Deployer:
            def namespace_of(self, instance: Instance) -> str:
                return "demo-abc12345"

            def apply(self, instance: Instance, build_result: BuildResult) -> None:
                pass

            def wait_until_ready(self, instance: Instance) -> DeploymentResult:
                raise DeploymentError("app never answered")

        repository = InMemoryInstanceRepository()
        service = InstanceService(
            Builder(), Deployer(), repository, projects=InMemoryProjectRepository()
        )
        instance = service.create_instance("demo", "repo", 8000)
        service.run_instance(instance.id)

        failed = repository.get(instance.id)
        self.assertEqual(failed.failed_step, InstanceStatus.STARTING)
        self.assertEqual(failed.namespace, "demo-abc12345")

    def test_fail_interrupted_instances_only_touches_intermediate_statuses(self) -> None:
        repository = InMemoryInstanceRepository()
        service = InstanceService(
            object(), object(), repository, projects=InMemoryProjectRepository()
        )
        environment_id = service.default_environment.id
        saved = {}
        for status in InstanceStatus:
            instance = Instance(
                id=status.value.lower(),
                name="demo",
                repository_url="repo",
                port=8000,
                environment_id=environment_id,
                status=status,
            )
            repository.save(instance)
            saved[status] = instance.id

        service.fail_interrupted_instances()

        for status in (
            InstanceStatus.BUILDING,
            InstanceStatus.DEPLOYING,
            InstanceStatus.STARTING,
        ):
            interrupted = repository.get(saved[status])
            self.assertEqual(interrupted.status, InstanceStatus.FAILED)
            self.assertEqual(interrupted.error, "Interrupted by an API restart.")
            self.assertEqual(interrupted.failed_step, status)
        for status in (InstanceStatus.QUEUED, InstanceStatus.READY, InstanceStatus.FAILED):
            untouched = repository.get(saved[status])
            self.assertEqual(untouched.status, status)
            self.assertIsNone(untouched.error)
            self.assertIsNone(untouched.failed_step)
