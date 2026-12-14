# Orbit backend

A FastAPI API that builds a Git repository's root-level `Dockerfile` as a local
Docker image, loads it into Minikube, deploys it, waits for it to become ready,
and returns a local URL.

This is a synchronous local proof of concept: the request stays open while the
image is built and the app starts. It does not use a registry, database, or
Ingress: project state is kept in memory and lost when the API restarts.

## Requirements

To run the API:

- Python 3.12 or newer
- [uv](https://docs.astral.sh/uv/)

To deploy instances, also install Git, Docker, Minikube, and `kubectl`. Keep
these tools available on `PATH` in the same environment as the API.

## Run locally

From the repository root, install the locked dependencies and start the API:

```shell
uv sync
uv run --directory src uvicorn api.main:app --reload
```

Open <http://localhost:8000/docs> to explore and call the API. The root
endpoint is available at <http://localhost:8000/>.

## Backend structure

The source is split into layers:

- `api/` defines HTTP routes, Pydantic schemas, and application wiring.
- `application/` coordinates instance creation and owns instance status changes.
- `shared/` contains the project, environment, instance, and result models,
  instance status, and shared errors.
- `infrastructure/` implements Git cloning, image builds, and deployment.

The API is the composition root: it injects infrastructure services into the
application service. The application layer does not depend on FastAPI or
infrastructure implementations.

## Deploy an instance

Start Docker and Minikube before making a deployment request:

```shell
minikube start --driver=docker
```

The Git repository must contain a `Dockerfile` at its root. The app is assumed
to listen on port `8000`; pass `port` if it listens on a different port.
Each backend service starts with an in-memory `default` project and its `main`
environment. New deployments are represented as instances in that environment.
Submit a request to `/instances` from the interactive API docs, with `curl`:

```bash
curl -X POST http://localhost:8000/instances \
  -H 'Content-Type: application/json' \
  -d '{
    "name": "demo",
    "repository_url": "https://github.com/your-user/your-fastapi-demo",
    "port": 8000
  }'
```

In PowerShell, use:

```powershell
$body = @{
  name = "demo"
  repository_url = "https://github.com/your-user/your-fastapi-demo"
  port = 8000
} | ConvertTo-Json

Invoke-RestMethod -Method Post `
  -Uri http://localhost:8000/instances `
  -ContentType "application/json" `
  -Body $body
```

The legacy `/projects` path remains available as an alias. On success, the API
returns HTTP `201` with the deployed instance, including its project and
environment IDs:

```json
{
  "id": "a1b2c3d4e5f6478899aabbccddeeff00",
  "name": "demo",
  "repository_url": "https://github.com/your-user/your-fastapi-demo",
  "environment_id": "e1f2c3d4e5f6478899aabbccddeeff00",
  "project_id": "default",
  "status": "READY",
  "url": "http://localhost:49152",
  "image": "orbit-project:a1b2c3d4e5f6478899aabbccddeeff00",
  "error": null
}
```

The default project and environment are currently held in memory and are not
persistent. The returned URL uses a local `kubectl port-forward`, so open it on
the same machine/environment where the API is running. The API reports Git,
image-build, and Kubernetes errors as HTTP `502` details.

## Read an instance

`GET /instances/{id}` returns the current state of an instance, with the same
fields as above:

```bash
curl http://localhost:8000/instances/a1b2c3d4e5f6478899aabbccddeeff00
```

It returns `404` for an unknown id and `422` for an id that is not 32 lowercase
hexadecimal characters. A failed instance has `status: "FAILED"` and its
message in `error`. The legacy `GET /projects/{id}` path remains available as
a deprecated alias.

## Example app

[`examples/fastapi-demo/`](examples/fastapi-demo/) contains a small FastAPI
app and Dockerfile that can be used as a deployment target. Publish that
directory as its own Git repository, then use its URL in the request above.
