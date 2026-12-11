class ProjectCreationError(RuntimeError):
    pass


class ProjectBuildError(ProjectCreationError):
    pass


class ProjectDeploymentError(ProjectCreationError):
    pass
