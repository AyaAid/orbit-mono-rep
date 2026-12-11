class BuildError(RuntimeError):
    pass


class DeploymentError(RuntimeError):
    pass


class ProjectNotFoundError(LookupError):
    def __init__(self, project_id: str) -> None:
        super().__init__(f"Project {project_id} not found")
        self.project_id = project_id
