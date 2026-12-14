# Orbit backend contract

This document describes the current synchronous deployment API and its domain
model. It is the contract for the implementation in `backend/`, not a
specification for planned PaaS features.

The backend clones a Git repository, builds its root-level `Dockerfile` into a
local Docker image, loads that image into Minikube, deploys one container,
waits for its rollout, and returns a local URL through `kubectl port-forward`.
Project and instance state is held in memory and is lost when the API restarts.

## Domain model

```text
Project (1) -> (N) Environment (1) -> (N) Instance
```

- `Project` is a logical project and contains a list of environments. A new
  project automatically receives an environment named `main`.
- `Environment` belongs to one project and contains its instances.
- `Instance` is a deployed application. It carries the former deployment
  project's repository, port, image, URL, status, and error fields, plus its
  `environment_id`.
- The application starts with one in-memory project named and identified as
  `default`. Its `main` environment is the destination for instances created
  through the current API.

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
              └── infrastructure/persistence/InMemoryInstanceRepository

shared/
  ├── Project, Environment, Instance, BuildResult, DeploymentResult
  ├── InstanceStatus
  └── BuildError, DeploymentError, InstanceNotFoundError
```

`InstanceService` owns instance creation, status changes, and persistence. It
saves an instance at creation and after every status transition. Build and
deployment implementations receive an `Instance` and return results; they do
not mutate its status. The repository stores copies, so changes become visible
to readers after `save()`.

The lifecycle is `QUEUED` → `BUILDING` → `DEPLOYING` → `STARTING` → `READY`.
On a handled `BuildError` or `DeploymentError`, the service records a
credential-redacted error, sets `FAILED`, saves the instance, and re-raises
the exception.

Build failures and deployment failures are returned from creation as HTTP
`502 Bad Gateway`. `InstanceNotFoundError` maps to HTTP `404 Not Found`.
Malformed instance IDs map to HTTP `422 Unprocessable Entity`.

## HTTP API

### `POST /instances`

Creates and synchronously deploys an instance in the `default` project's
`main` environment.

Request:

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

On success, the endpoint responds with HTTP `201 Created`:

```json
{
  "id": "a1b2c3d4e5f6478899aabbccddeeff00",
  "name": "demo",
  "repository_url": "https://github.com/user/demo",
  "environment_id": "e1b2c3d4e5f6478899aabbccddeeff00",
  "project_id": "default",
  "status": "READY",
  "url": "http://localhost:49152",
  "image": "orbit-project:a1b2c3d4e5f6478899aabbccddeeff00",
  "error": null
}
```

### `GET /instances/{instance_id}`

Returns the current state of a stored instance. The ID must be 32 lowercase
hexadecimal characters, matching the `uuid4().hex` format. `url`, `image`, and
`error` are `null` until their corresponding state is available.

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
image tag remains `orbit-project:<instance-id>` for compatibility.

`DeploymentService` loads the image into Minikube, applies a Kubernetes
Namespace, Deployment, and ClusterIP Service, waits for rollout, and starts a
local `kubectl port-forward`. The container and Service use the instance's
requested port.

This is a local synchronous proof of concept. It does not use a registry,
PostgreSQL, Ingress, or persistent storage. Deployment requires Git, Docker,
Minikube, and `kubectl` available on `PATH`.
