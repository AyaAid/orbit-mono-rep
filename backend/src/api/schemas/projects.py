from pydantic import BaseModel, Field

from shared import Project, ProjectStatus


class CreateProjectRequest(BaseModel):
    name: str = Field(min_length=1, max_length=63)
    repository_url: str = Field(min_length=1)
    port: int = Field(default=8000, ge=1, le=65535)


class ProjectResponse(BaseModel):
    id: str
    name: str
    repository_url: str
    status: ProjectStatus
    url: str | None
    image: str | None
    error: str | None

    @classmethod
    def from_project(cls, project: Project) -> "ProjectResponse":
        return cls(
            id=project.id,
            name=project.name,
            repository_url=project.repository_url,
            status=project.status,
            url=project.url,
            image=project.image,
            error=project.error,
        )