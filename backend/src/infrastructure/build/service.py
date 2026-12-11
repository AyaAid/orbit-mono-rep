from pathlib import Path
from tempfile import TemporaryDirectory

from infrastructure.build.docker import build_image
from infrastructure.build.git import clone_repository


class BuildService:
    def build(self, repository_url: str, project_id: str) -> str:
        image = f"poc-project:{project_id}"
        with TemporaryDirectory(prefix="poc-project-") as directory:
            repository_directory = Path(directory) / "repository"
            clone_repository(repository_url, repository_directory)
            build_image(repository_directory, image)
        return image