class BuildError(RuntimeError):
    pass


class DeploymentError(RuntimeError):
    pass


class InstanceNotFoundError(LookupError):
    def __init__(self, instance_id: str) -> None:
        super().__init__(f"Instance {instance_id} not found")
        self.instance_id = instance_id
