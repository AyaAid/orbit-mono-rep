from dataclasses import dataclass


@dataclass(frozen=True)
class Project:
    id: str
    name: str
    repository_url: str
    url: str
    image: str
