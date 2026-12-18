import unittest

from application.instance_service import InstanceService
from infrastructure.persistence import (
    InMemoryInstanceRepository,
    InMemoryProjectRepository,
)
from shared import (
    BuildResult,
    DeploymentResult,
    Instance,
    Project,
)


class Builder:
    def build(self, instance: Instance) -> BuildResult:
        return BuildResult(image=f"orbit-project:{instance.id}")


class Deployer:
    def namespace_of(self, instance: Instance) -> str:
        return "demo-abc12345"

    def apply(self, instance: Instance, build_result: BuildResult) -> None:
        return None

    def wait_until_ready(self, instance: Instance) -> DeploymentResult:
        return DeploymentResult(namespace="default-main", url="http://localhost:49152")


def start_service(
    instances: InMemoryInstanceRepository,
    projects: InMemoryProjectRepository,
) -> InstanceService:
    """Creates the service the way the API does at every start."""
    return InstanceService(Builder(), Deployer(), instances, projects=projects)


class DefaultProjectTests(unittest.TestCase):
    def setUp(self) -> None:
        # The repositories play the role of the database: they outlive a restart.
        self.instances = InMemoryInstanceRepository()
        self.projects = InMemoryProjectRepository()

    def test_first_start_creates_and_saves_the_default_project(self) -> None:
        service = start_service(self.instances, self.projects)

        stored = self.projects.get("default")
        self.assertIsNotNone(stored)
        self.assertEqual(stored.main_environment.id, service.default_environment.id)

    def test_restart_reuses_the_stored_main_environment(self) -> None:
        first_run = start_service(self.instances, self.projects)

        second_run = start_service(self.instances, self.projects)

        self.assertEqual(second_run.default_environment.id, first_run.default_environment.id)

    def test_instances_before_and_after_a_restart_share_main(self) -> None:
        before = start_service(self.instances, self.projects).create_instance(
            "demo", "https://example.com/demo.git", 8000
        )

        after = start_service(self.instances, self.projects).create_instance(
            "blog", "https://example.com/blog.git", 8000
        )

        self.assertEqual(after.environment_id, before.environment_id)

    def test_project_id_comes_from_the_instance_environment(self) -> None:
        other = Project.create(name="other")
        self.projects.save(other)
        service = start_service(self.instances, self.projects)
        instance = Instance(
            id="b" * 32,
            name="api",
            repository_url="https://example.com/api.git",
            port=8000,
            environment_id=other.main_environment.id,
        )

        self.assertEqual(service.project_id_of(instance), other.id)

    def test_project_id_of_an_instance_in_main_is_default(self) -> None:
        service = start_service(self.instances, self.projects)

        instance = service.create_instance("demo", "https://example.com/demo.git", 8000)

        self.assertEqual(service.project_id_of(instance), "default")

    def test_project_id_of_an_unknown_environment_is_an_error(self) -> None:
        service = start_service(self.instances, self.projects)
        orphan = Instance(
            id="c" * 32,
            name="orphan",
            repository_url="https://example.com/orphan.git",
            port=8000,
            environment_id="missing",
        )

        with self.assertRaises(LookupError):
            service.project_id_of(orphan)


if __name__ == "__main__":
    unittest.main()
