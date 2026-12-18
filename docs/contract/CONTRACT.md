# Orbit backend contract

This document describes the current deployment API and its domain
model. It is the contract for the implementation in `backend/`, not a
specification for planned PaaS features.

The backend clones a Git repository, builds its root-level `Dockerfile` into a
local Docker image, loads that image into Minikube, deploys one container,
waits for its rollout, and returns a local URL through `kubectl port-forward`.
Project, environment, and instance state is stored in PostgreSQL and survives
API restarts.

## Domain model

```text
Project (1) -> (N) Environment (1) -> (N) Instance
```

- `Project` is a logical project and contains a list of environments. A new
  project automatically receives an environment named `main`.
- `Environment` belongs to one project and contains its instances.
- `Instance` is a deployed application. It carries the former deployment
  project's repository, port, image, URL, status, and error fields, plus its
  `environment_id`, `namespace`, `failed_step`, and `created_at`.
- At startup, the application loads the project identified as `default` from
  the database, or creates and saves it with its `main` environment on the
  first start. The IDs therefore stay the same across restarts. This `main`
  environment is the destination for instances created through the current
  API.

`InstanceStatus` contains exactly these string values:

```text
QUEUED
BUILDING
DEPLOYING
STARTING
READY
FAILED
```

`BuildResult` contains the built image reference. `DeploymentResult` contains
the URL returned after the application is ready.

## Architecture

```text
api/main.py
  └── api/routes/instances.py
        └── application/InstanceService
              ├── infrastructure/build/BuildService
              ├── infrastructure/deployment/DeploymentService
              ├── infrastructure/persistence/PostgresInstanceRepository
              └── infrastructure/persistence/PostgresProjectRepository

shared/
  ├── Project, Environment, Instance, BuildResult, DeploymentResult
  ├── InstanceStatus
  ├── BuildError, DeploymentError, InstanceNotFoundError
  └── redact_secrets
```

`api/main.py` is the composition root. Importing it opens no connection:
`create_app()`, called by uvicorn (`api.main:create_app --factory`), reads
`DATABASE_URL` (`api/settings.py`), opens one shared connection pool, creates
the database tables if they do not exist, and injects the PostgreSQL
repositories. The API refuses to start, with an explicit message, when
`DATABASE_URL` is missing or the database does not answer within 10 seconds. In-memory repositories with the same methods exist for tests.

### Internal interfaces

The application layer depends on these `Protocol` interfaces, not on concrete
classes:

```python
class InstanceBuilder(Protocol):
    def build(self, instance: Instance) -> BuildResult: ...

class InstanceDeployer(Protocol):
    def apply(self, instance: Instance, build_result: BuildResult) -> None: ...
    def wait_until_ready(self, instance: Instance) -> DeploymentResult: ...

class InstanceRepository(Protocol):
    def get(self, instance_id: str) -> Instance | None: ...
    def save(self, instance: Instance) -> None: ...

class ProjectRepository(Protocol):
    def get(self, project_id: str) -> Project | None: ...
    def save(self, project: Project) -> None: ...
    def get_by_environment(self, environment_id: str) -> Project | None: ...
```

`ProjectRepository.save()` stores a project with its environments. Instances
are stored only through `InstanceRepository`; `Environment.instances` is not
persisted.

### Database schema

| Table | Columns |
|---|---|
| `projects` | `id`, `name`, `created_at`, `updated_at` |
| `environments` | `id`, `project_id` → `projects`, `name` (unique per project), `created_at`, `updated_at` |
| `instances` | `id`, `environment_id` → `environments`, `name`, `repository_url`, `port` (1–65535), `status` (one of the six statuses), `url`, `image`, `error`, `namespace`, `failed_step`, `created_at`, `updated_at` |

Tables are created with `CREATE TABLE IF NOT EXISTS`, and the `namespace` and
`failed_step` columns of `instances` are added with `ADD COLUMN IF NOT EXISTS`,
so an existing database is upgraded at startup. There is no migration tool
yet: any other change to an existing table must be applied by hand.

`InstanceService` owns instance creation, status changes, and persistence. It
saves an instance at creation and after every status transition. Build and
deployment implementations receive an `Instance` and return results; they do
not mutate its status. The repository stores copies, so changes become visible
to readers after `save()`.

The lifecycle is `QUEUED` → `BUILDING` → `DEPLOYING` → `STARTING` → `READY`.
`create_instance()` only saves the instance as `QUEUED`. `run_instance()`
then runs the build and deployment, outside the HTTP request. On a handled
`BuildError` or `DeploymentError`, it records a credential-redacted error, sets
`FAILED`, and saves the instance; it does not re-raise. Any other exception
sets `FAILED` with the generic error `Unexpected error during deployment.` and
is logged with its traceback, so no instance stays in an intermediate status
because of a crash. In every failure, `failed_step` records the status the
instance was in (`BUILDING`, `DEPLOYING`, or `STARTING`).

At API startup, `fail_interrupted_instances()` sets `FAILED`, with the error
`Interrupted by an API restart.`, every instance left in `BUILDING`,
`DEPLOYING`, or `STARTING`: their workflow died with the previous process.
This assumes a single API process.

Responses never expose URL credentials: `repository_url` is returned with
`user:token@` replaced by `***@`. The full URL is kept in the database because
the build needs it to clone private repositories, so the token is stored in
plain text.

Build and deployment failures are not HTTP errors: they appear on the instance
as `status: "FAILED"` and `error`, read with `GET /instances/{instance_id}`.
`InstanceNotFoundError` maps to HTTP `404 Not Found`.
Malformed instance IDs map to HTTP `422 Unprocessable Entity`.

## HTTP API

### `POST /instances`

Creates an instance in the `default` project's `main` environment and starts
its build and deployment in the background. The response does not wait for
them: poll `GET /instances/{instance_id}` until the status is `READY` or
`FAILED`.

Request:

```json
{
  "name": "demo",
  "repository_url": "https://github.com/user/demo",
  "port": 8000
}
```

| Field | Required | Rule |
|---|---|---|
| `name` | yes | 1–63 characters, only lowercase letters, digits and hyphens (`[a-z0-9-]`). It is used in the image and namespace names. |
| `repository_url` | yes | A Git URL using `http` or `https`, with a host. Surrounding whitespace is trimmed. `ssh`, `git@…`, `file://` and local paths are rejected. |
| `port` | no | Integer from 1 through 65535. **Defaults to `8000`** when omitted. |

Invalid fields are rejected with HTTP `422 Unprocessable Entity` before any
instance is created or saved.

The endpoint responds with HTTP `202 Accepted` and the `QUEUED` instance:

```json
{
  "id": "a1b2c3d4e5f6478899aabbccddeeff00",
  "name": "demo",
  "repository_url": "https://github.com/user/demo",
  "environment_id": "e1b2c3d4e5f6478899aabbccddeeff00",
  "project_id": "default",
  "status": "QUEUED",
  "url": null,
  "image": null,
  "error": null,
  "namespace": null,
  "failed_step": null,
  "created_at": "2026-12-17T09:30:00Z"
}
```

### `GET /instances/{instance_id}`

Returns the current state of a stored instance. The ID must be 32 lowercase
hexadecimal characters, matching the `uuid4().hex` format. `url`, `image`,
`error`, `namespace`, and `failed_step` are always present and are `null` until
their corresponding state is available.

| Field | Value |
|---|---|
| `created_at` | ISO 8601 UTC date of the instance creation. |
| `image` | Built image reference, `null` until the build finishes. |
| `namespace` | Kubernetes namespace actually created (`<name>-<first 8 characters of the id>`), recorded when the deployment starts (status `DEPLOYING`), so it is also set when the instance fails at `DEPLOYING` or `STARTING`; `null` before. |
| `failed_step` | Status the instance was in when it failed (`BUILDING`, `DEPLOYING`, or `STARTING`), `null` unless the status is `FAILED`. |

None of these fields carries a credential.

| Status | Meaning |
|---|---|
| `200 OK` | The instance exists |
| `404 Not Found` | No instance has this ID |
| `422 Unprocessable Entity` | The ID is malformed |

### Legacy `/projects` paths

`POST /projects` and `GET /projects/{instance_id}` remain available as
deprecated aliases for the matching `/instances` operations. They return
instance responses; new clients should use `/instances`.

### `GET /`

Returns:

```json
{
  "message": "Orbit API"
}
```

## Deployment behavior

`BuildService` clones `Instance.repository_url` into a temporary directory,
requires a root-level `Dockerfile`, and builds the image locally. The current
image tag remains `orbit-project:<instance-id>` for compatibility. When the
Docker build fails, the instance `error` keeps only the last `ERROR` line of
the build output (or its last three lines when there is none); the full output
goes to the server logs.

`DeploymentService` loads the image into Minikube, applies a Kubernetes
Namespace, Deployment, and ClusterIP Service, waits for rollout, and starts a
local `kubectl port-forward`. The container and Service use the instance's
requested port. The Deployment has a TCP readiness probe on that port, so the
rollout only completes once the app is listening; the port-forward is checked
again half a second after its first connection, and a forward that already died
fails the deployment instead of returning a dead URL.

This is a local proof of concept. It does not use a registry or
Ingress. Deployment requires Git, Docker,
Minikube, and `kubectl` available on `PATH`.
