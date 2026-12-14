from dataclasses import replace
from threading import Lock

from shared import Instance


class InMemoryInstanceRepository:
    def __init__(self) -> None:
        self._instances: dict[str, Instance] = {}
        self._lock = Lock()

    def get(self, instance_id: str) -> Instance | None:
        with self._lock:
            instance = self._instances.get(instance_id)
            return replace(instance) if instance is not None else None

    def save(self, instance: Instance) -> None:
        with self._lock:
            self._instances[instance.id] = replace(instance)