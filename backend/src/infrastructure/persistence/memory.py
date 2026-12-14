from dataclasses import replace
from threading import Lock

from shared import Project


class InMemoryProjectRepository:
    def __init__(self) -> None:
        self._projects: dict[str, Project] = {}
        self._lock = Lock()

    def get(self, project_id: str) -> Project | None:
        with self._lock:
            project = self._projects.get(project_id)
            return replace(project) if project is not None else None

    def save(self, project: Project) -> None:
        with self._lock:
            self._projects[project.id] = replace(project)