import subprocess
from pathlib import Path

from application.errors import ProjectBuildError


class GitCloneError(ProjectBuildError):
    pass


def clone_repository(repository_url: str, destination: Path) -> None:
    try:
        result = subprocess.run(
            ["git", "clone", "--depth", "1", "--", repository_url, str(destination)],
            capture_output=True,
            text=True,
            timeout=300,
            check=False,
        )
    except FileNotFoundError as exc:
        raise GitCloneError("Git is not installed or is not available on PATH.") from exc
    except subprocess.TimeoutExpired as exc:
        raise GitCloneError("Git clone exceeded the 300-second time limit.") from exc
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip()
        raise GitCloneError(f"Git clone failed: {detail}")