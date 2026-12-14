from pathlib import Path
from tempfile import TemporaryDirectory

from shared import BuildResult, Instance

from infrastructure.build.docker import build_image
from infrastructure.build.git import clone_repository


class BuildService:
    def build(self, instance: Instance) -> BuildResult:
        image = f"orbit-project:{instance.id}"
        with TemporaryDirectory(prefix="orbit-project-") as directory:
            repository_directory = Path(directory) / "repository"
            clone_repository(instance.repository_url, repository_directory)
            build_image(repository_directory, image)
        return BuildResult(image=image)