from pydantic import BaseModel, Field

from shared import Instance, InstanceStatus, redact_secrets


class CreateInstanceRequest(BaseModel):
    name: str = Field(min_length=1, max_length=63)
    repository_url: str = Field(min_length=1)
    port: int = Field(default=8000, ge=1, le=65535)


class InstanceResponse(BaseModel):
    id: str
    name: str
    repository_url: str
    environment_id: str
    project_id: str
    status: InstanceStatus
    url: str | None
    image: str | None
    error: str | None

    @classmethod
    def from_instance(cls, instance: Instance, *, project_id: str) -> "InstanceResponse":
        return cls(
            id=instance.id,
            name=instance.name,
            repository_url=redact_secrets(instance.repository_url),
            environment_id=instance.environment_id,
            project_id=project_id,
            status=instance.status,
            url=instance.url,
            image=instance.image,
            error=instance.error,
        )
