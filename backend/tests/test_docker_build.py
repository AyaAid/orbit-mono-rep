import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from infrastructure.build.docker import ImageBuildError, build_image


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

    @patch("infrastructure.build.docker.subprocess.run")
    def test_build_failure_keeps_only_the_last_error_line(self, run) -> None:
        run.return_value.returncode = 1
        run.return_value.stdout = ""
        run.return_value.stderr = (
            "#1 [internal] load build definition from Dockerfile\n"
            "#2 ERROR: failed to authorize: 401 Unauthorized\n"
            "------\n"
            "Dockerfile:1\n"
            "ERROR: failed to build: failed to solve: 401 Unauthorized\n"
            "\n"
            "View build details: docker-desktop://dashboard/build/x\n"
        )

        with tempfile.TemporaryDirectory() as directory:
            repository = Path(directory)
            (repository / "Dockerfile").write_text("FROM scratch\n")
            with self.assertLogs("infrastructure.build.docker", level="ERROR") as logs:
                with self.assertRaises(ImageBuildError) as caught:
                    build_image(repository, "orbit-project:test")

        self.assertEqual(
            str(caught.exception),
            "Docker image build failed: failed to build: failed to solve: 401 Unauthorized",
        )
        self.assertIn("load build definition", logs.output[0])

    @patch("infrastructure.build.docker.subprocess.run")
    def test_build_failure_without_error_line_keeps_the_last_lines(self, run) -> None:
        run.return_value.returncode = 1
        run.return_value.stdout = ""
        run.return_value.stderr = "line 1\nline 2\nline 3\nline 4\nline 5\nline 6\n"

        with tempfile.TemporaryDirectory() as directory:
            repository = Path(directory)
            (repository / "Dockerfile").write_text("FROM scratch\n")
            with self.assertLogs("infrastructure.build.docker", level="ERROR"):
                with self.assertRaises(ImageBuildError) as caught:
                    build_image(repository, "orbit-project:test")

        self.assertEqual(
            str(caught.exception),
            "Docker image build failed: line 4\nline 5\nline 6",
        )
