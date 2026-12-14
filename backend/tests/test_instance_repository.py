import unittest

from infrastructure.persistence import InMemoryInstanceRepository
from shared import Instance, InstanceStatus

INSTANCE_ID = "a1b2c3d4e5f6478899aabbccddeeff00"


def make_instance() -> Instance:
    return Instance(
        id=INSTANCE_ID,
        name="demo",
        repository_url="https://example.com/demo.git",
        port=8000,
        environment_id="main",
    )


class InMemoryInstanceRepositoryTests(unittest.TestCase):
    def test_get_returns_saved_instance(self) -> None:
        repository = InMemoryInstanceRepository()
        repository.save(make_instance())

        instance = repository.get(INSTANCE_ID)

        self.assertIsNotNone(instance)
        self.assertEqual(instance.name, "demo")

    def test_get_returns_none_for_unknown_id(self) -> None:
        repository = InMemoryInstanceRepository()

        self.assertIsNone(repository.get(INSTANCE_ID))

    def test_changes_are_visible_only_after_save(self) -> None:
        repository = InMemoryInstanceRepository()
        instance = make_instance()
        repository.save(instance)

        instance.status = InstanceStatus.BUILDING
        self.assertEqual(repository.get(INSTANCE_ID).status, InstanceStatus.QUEUED)

        repository.save(instance)
        self.assertEqual(repository.get(INSTANCE_ID).status, InstanceStatus.BUILDING)
