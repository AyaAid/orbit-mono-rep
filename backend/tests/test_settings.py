import unittest

from api.settings import ConfigurationError, load_settings

DATABASE_URL = "postgresql://orbit:s3cr3t@postgres:5432/orbit"


class LoadSettingsTests(unittest.TestCase):
    def test_reads_database_url_from_environment(self) -> None:
        settings = load_settings({"DATABASE_URL": DATABASE_URL})

        self.assertEqual(settings.database_url, DATABASE_URL)

    def test_missing_database_url_is_an_error(self) -> None:
        with self.assertRaisesRegex(ConfigurationError, "DATABASE_URL"):
            load_settings({})

    def test_blank_database_url_is_an_error(self) -> None:
        with self.assertRaises(ConfigurationError):
            load_settings({"DATABASE_URL": "   "})

    def test_repr_does_not_show_the_password(self) -> None:
        settings = load_settings({"DATABASE_URL": DATABASE_URL})

        self.assertNotIn("s3cr3t", repr(settings))
