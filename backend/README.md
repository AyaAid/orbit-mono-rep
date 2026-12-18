# Orbit backend

A FastAPI API that builds a Git repository's root-level `Dockerfile` as a local
Docker image, loads it into Minikube, deploys it, waits for it to become ready,
and returns a local URL.

This is a local proof of concept: `POST /instances` answers right away and the
image is built and the app started in the background. Project and instance
state is stored in PostgreSQL. It does not use a registry or Ingress.

## Requirements

To run the API:

- Python 3.12 or newer
- [uv](https://docs.astral.sh/uv/)
- A PostgreSQL database (Docker Compose file provided in `infra/`)

To deploy instances, also install Git, Docker, Minikube, and `kubectl`. Keep
these tools available on `PATH` in the same environment as the API.

## Database

Start the development PostgreSQL from the repository root:

```shell
docker compose -f infra/docker-compose.yml up -d
```

The API reads its connection from the `DATABASE_URL` environment variable and
refuses to start without it. Tables are created at startup if they do not
exist:

```shell
export DATABASE_URL=postgresql://orbit:orbit-dev-password@localhost:5432/orbit
```

`orbit-dev-password` is the local default; set `POSTGRES_PASSWORD` before
`docker compose up` to use another one.

## Run locally

From the `backend/` directory, install the locked dependencies and start the
API (with `DATABASE_URL` set):

```shell
uv sync
uv run --directory src uvicorn api.main:create_app --factory --reload
```

Open <http://localhost:8000/docs> to explore and call the API. The root
endpoint is available at <http://localhost:8000/>.

## Format and lint

```shell
uv run ruff format .
uv run ruff check --fix .
```

From the repository root, `make format` and `make check` run Prettier for the
frontend and ruff for the backend.

## Run the tests

```shell
uv run --directory src python -m unittest discover -s ../tests
```

PostgreSQL tests are skipped unless `TEST_DATABASE_URL` points to a dedicated
test database. They drop and recreate the tables, so never point it at the
development database:

```shell
docker compose -f ../infra/docker-compose.yml exec postgres createdb -U orbit orbit_test
export TEST_DATABASE_URL=postgresql://orbit:orbit-dev-password@localhost:5432/orbit_test
```

## Backend structure

The source is split into layers:

- `api/` defines HTTP routes, Pydantic schemas, and application wiring.
- `application/` coordinates instance creation and owns instance status changes.
- `shared/` contains the project, environment, instance, and result models,
  instance status, and shared errors.
- `infrastructure/` implements Git cloning, image builds, deployment, and
  PostgreSQL persistence.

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
At startup the API loads the `default` project and its `main` environment
from the database, creating them on the first start. New deployments are represented as instances in that environment.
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

The legacy `/projects` path remains available as an alias. The API
returns HTTP `202` with the instance in `QUEUED` status, including its project
and environment IDs. Build and deployment continue in the background: read the
instance with `GET /instances/{id}` until its status is `READY` or `FAILED`:

```json
{
  "id": "a1b2c3d4e5f6478899aabbccddeeff00",
  "name": "demo",
  "repository_url": "https://github.com/your-user/your-fastapi-demo",
  "environment_id": "e1f2c3d4e5f6478899aabbccddeeff00",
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

Credentials in `repository_url` (`https://user:token@…`) are returned as
`https://***@…`. **The token is stored in plain text in the database**: the
build needs the full URL to clone a private repository. The returned URL uses a local `kubectl port-forward`, so open it on
the same machine/environment where the API is running. Git, image-build, and
Kubernetes errors do not fail the request: the instance becomes `FAILED` and
the message is in its `error` field. At startup, instances left in `BUILDING`,
`DEPLOYING`, or `STARTING` by a previous run are set to `FAILED`; run a single
API process (no `--workers`) for this to be safe.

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
