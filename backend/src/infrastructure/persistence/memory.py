from collections.abc import Iterable
from copy import deepcopy
from dataclasses import replace
from threading import Lock

from shared import Instance, InstanceStatus, Project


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

    def list_by_status(self, statuses: Iterable[InstanceStatus]) -> list[Instance]:
        wanted = set(statuses)
        with self._lock:
            return [replace(i) for i in self._instances.values() if i.status in wanted]


class InMemoryProjectRepository:
    def __init__(self) -> None:
        self._projects: dict[str, Project] = {}
        self._lock = Lock()

    def get(self, project_id: str) -> Project | None:
        with self._lock:
            project = self._projects.get(project_id)
            return deepcopy(project) if project is not None else None

    def save(self, project: Project) -> None:
        with self._lock:
            self._projects[project.id] = deepcopy(project)

    def get_by_environment(self, environment_id: str) -> Project | None:
        with self._lock:
            for project in self._projects.values():
                for environment in project.environments:
                    if environment.id == environment_id:
                        return deepcopy(project)
        return None
