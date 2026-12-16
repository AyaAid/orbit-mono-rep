import os
from collections.abc import Mapping
from dataclasses import dataclass, field


class ConfigurationError(Exception):
    pass


@dataclass(frozen=True)
class Settings:
    database_url: str = field(repr=False)

def load_settings(environ: Mapping[str, str] = os.environ) -> Settings:
    database_url = environ.get("DATABASE_URL", "").strip()

    if not database_url:
        raise ConfigurationError(
            "DATABASE_URL is not set. Example: "
            "postgresql://orbit:<password>@localhost:5432/orbit"
        )

    return Settings(database_url=database_url)
