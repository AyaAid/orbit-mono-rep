import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from infrastructure.build.docker import build_image


class DockerBuildTests(unittest.TestCase):
    @patch("infrastructure.build.docker.subprocess.run")
    def test_build_image_uses_local_docker_cli(self, run) -> None:
        run.return_value.returncode = 0
        run.return_value.stderr = ""
        run.return_value.stdout = ""

        with tempfile.TemporaryDirectory() as directory:
            repository = Path(directory)
            (repository / "Dockerfile").write_text("FROM scratch\n")
            build_image(repository, "orbit-project:test")

        command = run.call_args.args[0]
        self.assertEqual(command[:4], ["docker", "build", "--tag", "orbit-project:test"])
        self.assertEqual(command[4], str(repository))
        self.assertEqual(run.call_args.kwargs["timeout"], 900)
