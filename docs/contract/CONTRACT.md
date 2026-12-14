# Orbit backend contract

This document describes the backend architecture and behavior implemented in
`backend/`. It is the contract for the current synchronous local deployment
flow, not a specification for planned PaaS features.

The backend clones a Git repository, builds its root-level `Dockerfile` into
the local Docker engine, loads that image into Minikube, deploys one container,
waits for its rollout, and returns a local URL through `kubectl port-forward`.
It does not currently use a registry, PostgreSQL, Ingress, or asynchronous
project processing. Project state is kept in memory by the API process, so it
is lost when the API restarts.

## Architecture and responsibilities

```text
api/main.py
  └── API routes and dependency wiring
        └── application/ProjectService (workflow and status owner)
              ├── infrastructure/build/BuildService
              ├── infrastructure/deployment/DeploymentService
              └── infrastructure/persistence/InMemoryProjectRepository

shared/
  ├── Project, BuildResult, DeploymentResult
  ├── ProjectStatus
  └── BuildError, DeploymentError, ProjectNotFoundError
```

| Layer | Responsibility |
| --- | --- |
| `api/` | FastAPI application, request/response schemas, HTTP error mapping |
| `application/` | Orchestrate project creation and lookup through builder/deployer/repository protocols |
| `shared/` | Canonical models, status enum, and cross-layer exceptions |
| `infrastructure/build/` | Clone repositories and build local Docker images |
| `infrastructure/deployment/` | Load images into Minikube and manage Kubernetes resources |
| `infrastructure/persistence/` | Store project state (in memory until PostgreSQL is added) |

`api/main.py` is the composition root. `ProjectService` owns the workflow and is
the only component that changes `Project.status`. Infrastructure services
return results and must not mutate project status. `shared/` does not import
from application or infrastructure layers.

## Shared models and statuses

`Project` contains `id`, `name`, `repository_url`, and `port`, plus mutable
workflow fields: `status`, `url`, `image`, and `error`. New projects start with
status `QUEUED`; `url`, `image`, and `error` are initially `None`.

`BuildResult` contains the built image reference. `DeploymentResult` contains
the URL returned after the application is ready.

`ProjectStatus` contains exactly these string values:

```text
QUEUED
BUILDING
DEPLOYING
STARTING
READY
FAILED
```

## Internal Python interfaces

The application layer defines the protocols consumed by `ProjectService`:

```python
class ProjectBuilder(Protocol):
    def build(self, project: Project) -> BuildResult: ...


class ProjectDeployer(Protocol):
    def apply(self, project: Project, build_result: BuildResult) -> None: ...
    def wait_until_ready(self, project: Project) -> DeploymentResult: ...


class ProjectRepository(Protocol):
    def get(self, project_id: str) -> Project | None: ...
    def save(self, project: Project) -> None: ...
```

The infrastructure implementations provide those operations:

```python
class BuildService:
    def build(self, project: Project) -> BuildResult: ...


class DeploymentService:
    def apply(self, project: Project, build_result: BuildResult) -> None: ...
    def wait_until_ready(self, project: Project) -> DeploymentResult: ...


class InMemoryProjectRepository:
    def get(self, project_id: str) -> Project | None: ...
    def save(self, project: Project) -> None: ...
```

Only `ProjectService` writes `project.status`. It creates a project as
`QUEUED`, then sets `BUILDING` before building, `DEPLOYING` before applying
Kubernetes resources, `STARTING` before waiting for readiness, and `READY` on
success. On a handled `BuildError` or `DeploymentError`, it stores the error
message in `project.error`, sets `FAILED` and re-raises the exception.
Credentials in URLs (`scheme://user:secret@host`) are replaced with
`scheme://***@host` before the message is stored.

`ProjectService` saves the project through its `ProjectRepository` at creation
and after every status change, so the stored state always matches the latest
status. `get_project(project_id)` reads it back and raises
`ProjectNotFoundError` when the repository has no project with that id.

The current implementation, `InMemoryProjectRepository`, stores copies of the
projects in process memory: a change is visible only after `save()`. A
PostgreSQL implementation will replace it in `api/main.py` without changing
the service or the routes.

## Build contract and errors

`BuildService.build(project)` shallow-clones `project.repository_url` into a
temporary directory, requires a root-level `Dockerfile`, and runs:

```text
docker build --tag orbit-project:<project-id> <cloned-repository>
```

It returns `BuildResult(image="orbit-project:<project-id>")`. The image is
built in the local Docker engine; it is not pushed to a registry.

The exception hierarchy is:

```text
RuntimeError
├── BuildError
│   ├── GitCloneError
│   └── ImageBuildError
└── DeploymentError
```

`GitCloneError` is a `BuildError` because cloning is a required stage of
`BuildService.build`: if the repository cannot be fetched, the image cannot be
built. `GitCloneError` retains the specific cause while allowing
`ProjectService` and the API to handle all build-stage failures consistently.
`ImageBuildError` similarly covers a missing Dockerfile, an unavailable Docker
CLI, a timeout, or a failed Docker build.

`BuildError` and `DeploymentError` are defined in `shared/errors.py`.
`GitCloneError` and `ImageBuildError` are defined beside their build
implementations under `infrastructure/build/`.

## Deployment contract and errors

`DeploymentService.apply(project, build_result)`:

1. Loads the locally built image into Minikube with `minikube image load`.
2. Applies a Kubernetes Namespace, one Deployment, and one ClusterIP Service
   using `kubectl --context=minikube`.
3. Configures the container to use the loaded image with
   `imagePullPolicy: Never`.

The namespace is derived from a sanitized, lowercase project name (up to 40
characters) and the first eight characters of the project ID. The application
container and Service use the requested project port.

`DeploymentService.wait_until_ready(project)` waits for the Deployment rollout,
starts `kubectl port-forward` on an available local port, and returns a
`DeploymentResult` such as:

```json
{
  "url": "http://localhost:49152"
}
```

Failures to run Minikube or `kubectl`, command timeouts, unsuccessful commands,
and port-forward failures are reported as `DeploymentError`.

## HTTP API

### `POST /projects`

The endpoint accepts:

```json
{
  "name": "demo",
  "repository_url": "https://github.com/user/demo",
  "port": 8000
}
```

`name` is required and must contain 1–63 characters. `repository_url` is
required and must be non-empty. `port` is an integer from 1 through 65535 and
defaults to 8000.

On success, the endpoint waits for the complete build and deployment workflow
and responds with HTTP `201 Created`:

```json
{
  "id": "a1b2c3d4e5f6478899aabbccddeeff00",
  "name": "demo",
  "repository_url": "https://github.com/user/demo",
  "status": "READY",
  "url": "http://localhost:49152",
  "image": "orbit-project:a1b2c3d4e5f6478899aabbccddeeff00",
  "error": null
}
```

`ProjectResponse.status` uses the shared `ProjectStatus` enum. Validation
errors are returned by FastAPI as HTTP `422`. A `BuildError` or
`DeploymentError` is returned as HTTP `502 Bad Gateway`, with its message in
`detail`; unexpected exceptions are not converted into success-shaped
responses.

### `GET /projects/{project_id}`

Returns the current state of a project, as stored by the repository. The
response uses the same `ProjectResponse` model as `POST /projects`:

```json
{
  "id": "a1b2c3d4e5f6478899aabbccddeeff00",
  "name": "demo",
  "repository_url": "https://github.com/user/demo",
  "status": "FAILED",
  "url": null,
  "image": null,
  "error": "docker build failed"
}
```

`url` and `image` are `null` until the matching stage has completed; `error`
is `null` unless the status is `FAILED`. `ProjectResponse` lists every public
field explicitly: internal values such as the container port, passwords or
`DATABASE_URL` are never returned.

| Status | When |
| --- | --- |
| `200 OK` | The project exists |
| `404 Not Found` | The id is well formed but unknown: `{"detail": "Project <id> not found"}` |
| `422 Unprocessable Entity` | The id is not 32 lowercase hexadecimal characters (the `uuid4().hex` format) |

### `GET /`

Returns the API message:

```json
{
  "message": "Orbit API"
}
```

## Runtime requirements and limits

Run the API from the backend project with Python 3.12 or newer and `uv`.
Project deployment additionally requires Git, Docker with a running local
daemon, Minikube, and `kubectl` available on `PATH`. Start Minikube with the
Docker driver before creating projects.

The current implementation is a local synchronous proof of concept. It
supports a single container per project and assumes the repository's root
`Dockerfile` listens on the supplied port. It does not create PostgreSQL
instances, Ingresses, or registry images; those features are outside this
contract. Project records live only in the API process memory until the
PostgreSQL repository is added.
