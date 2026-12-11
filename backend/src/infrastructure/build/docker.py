import subprocess
from pathlib import Path

from application.errors import ProjectBuildError


class ImageBuildError(ProjectBuildError):
    pass


def build_image(repository_directory: Path, image: str) -> None:
    dockerfile = repository_directory / "Dockerfile"
    if not dockerfile.is_file():
        raise ImageBuildError("The cloned repository must contain a root-level Dockerfile.")

    try:
        result = subprocess.run(
            [
                "minikube",
                "image",
                "build",
                "--tag",
                image,
                str(repository_directory),
            ],
            capture_output=True,
            text=True,
            timeout=900,
            check=False,
        )
    except FileNotFoundError as exc:
        raise ImageBuildError(
            "Minikube is not installed or is not available on PATH."
        ) from exc
    except subprocess.TimeoutExpired as exc:
        raise ImageBuildError("The image build exceeded the 900-second time limit.") from exc
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip()
        raise ImageBuildError(f"Minikube image build failed: {detail}")