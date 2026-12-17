import logging
import subprocess
from pathlib import Path

from shared import BuildError

logger = logging.getLogger(__name__)

SUMMARY_LINES = 3


class ImageBuildError(BuildError):
    pass


def _summarize_build_failure(detail: str) -> str:
    lines = [line for line in detail.splitlines() if line.strip()]
    errors = [line for line in lines if line.startswith("ERROR")]
    if errors:
        return errors[-1].removeprefix("ERROR:").strip()
    return "\n".join(lines[-SUMMARY_LINES:])


def build_image(repository_directory: Path, image: str) -> None:
    dockerfile = repository_directory / "Dockerfile"
    if not dockerfile.is_file():
        raise ImageBuildError("The cloned repository must contain a root-level Dockerfile.")

    try:
        result = subprocess.run(
            [
                "docker",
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
        raise ImageBuildError("Docker is not installed or is not available on PATH.") from exc
    except subprocess.TimeoutExpired as exc:
        raise ImageBuildError("Docker image build exceeded the 900-second time limit.") from exc
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip()
        logger.error("Docker build of %s failed:\n%s", image, detail)
        raise ImageBuildError(f"Docker image build failed: {_summarize_build_failure(detail)}")
