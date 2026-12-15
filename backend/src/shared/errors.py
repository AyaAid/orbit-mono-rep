class BuildError(RuntimeError):
    pass


class DeploymentError(RuntimeError):
    """Base error for deployment failures."""


class DeploymentResourceError(DeploymentError):
    """Raised when applying or exposing Kubernetes resources fails."""


class DeploymentTimeoutError(DeploymentError):
    """Raised when a deployment step exceeds its time limit."""


class DeploymentImageError(DeploymentError):
    """Raised when the container image is invalid or cannot be loaded or pulled."""


class InstanceNotFoundError(LookupError):
    def __init__(self, instance_id: str) -> None:
        super().__init__(f"Instance {instance_id} not found")
        self.instance_id = instance_id
