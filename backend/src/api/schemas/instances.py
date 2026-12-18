from datetime import datetime
from urllib.parse import urlsplit

from pydantic import BaseModel, Field, field_validator

from shared import Instance, InstanceStatus, redact_secrets

DEFAULT_PORT = 8000


class CreateInstanceRequest(BaseModel):
    name: str = Field(min_length=1, max_length=63, pattern=r"^[a-z0-9-]+$")
    repository_url: str = Field(min_length=1)
    port: int = Field(default=DEFAULT_PORT, ge=1, le=65535)

    @field_validator("repository_url")
    @classmethod
    def repository_url_must_be_http_git_url(cls, value: str) -> str:
        value = value.strip()
        try:
            parts = urlsplit(value)
            hostname = parts.hostname
        except ValueError:
            raise ValueError("repository_url must be a valid URL") from None
        if parts.scheme.lower() not in {"http", "https"}:
            raise ValueError("repository_url must be an http(s) Git URL")
        if not hostname:
            raise ValueError("repository_url must include a host")
        return value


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
    namespace: str | None
    failed_step: InstanceStatus | None
    created_at: datetime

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
            namespace=instance.namespace,
            failed_step=instance.failed_step,
            created_at=instance.created_at,
        )
