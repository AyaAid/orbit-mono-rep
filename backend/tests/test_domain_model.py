import unittest

from shared import Environment, Project


class ProjectTests(unittest.TestCase):
    def test_create_gives_a_new_project_a_main_environment(self) -> None:
        project = Project.create(name="demo")

        self.assertEqual(len(project.environments), 1)
        main = project.environments[0]
        self.assertEqual(main.name, "main")
        self.assertEqual(main.project_id, project.id)
        self.assertRegex(project.id, r"^[0-9a-f]{32}$")
        self.assertRegex(main.id, r"^[0-9a-f]{32}$")

    def test_create_accepts_a_fixed_id(self) -> None:
        project = Project.create(name="default", project_id="default")

        self.assertEqual(project.id, "default")
        self.assertEqual(project.main_environment.project_id, "default")

    def test_constructor_does_not_add_environments(self) -> None:
        project = Project(id="project-1", name="demo")

        self.assertEqual(project.environments, [])

    def test_constructor_keeps_the_environments_it_is_given(self) -> None:
        main = Environment(id="environment-1", name="main", project_id="project-1")

        project = Project(id="project-1", name="demo", environments=[main])

        self.assertEqual(project.environments, [main])
        self.assertIs(project.main_environment, main)

    def test_a_project_accepts_more_environments(self) -> None:
        project = Project.create(name="demo")
        staging = Environment(id="environment-2", name="staging", project_id=project.id)

        project.environments.append(staging)

        self.assertEqual(
            [environment.name for environment in project.environments],
            ["main", "staging"],
        )
