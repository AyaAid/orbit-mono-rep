# Minikube deployment POC

A small FastAPI API that deploys a Git repository to a local Minikube cluster.
`POST /projects` clones the repository, builds its root-level `Dockerfile` into
Minikube's image store, deploys one container behind a Kubernetes Service,
waits for the deployment to become ready, and returns a local URL.

This is a synchronous local proof of concept: the request stays open while the
image is built and the app starts. It does not use a registry, database,
Ingress, or persistent project storage.

## Requirements

To run the API:

- Python 3.12 or newer
- [uv](https://docs.astral.sh/uv/)

To deploy projects, also install Git, Docker, Minikube, and `kubectl`. Keep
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
- `application/` coordinates project creation through builder/deployer
  interfaces.
- `domain/` contains the core project model.
- `infrastructure/` implements Git cloning, image builds, and deployment.

The API is the composition root: it injects infrastructure services into the
application service. The application layer does not depend on FastAPI or
infrastructure implementations.

## Deploy a project

Start Docker and Minikube before making a deployment request:

```shell
minikube start --driver=docker
```

The Git repository must contain a `Dockerfile` at its root. The app is assumed
to listen on port `8000`; pass `port` if it listens on a different port.
Submit a request from the interactive API docs, with `curl`:

```bash
curl -X POST http://localhost:8000/projects \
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
  -Uri http://localhost:8000/projects `
  -ContentType "application/json" `
  -Body $body
```

On success, the API returns HTTP `201` with `status: "READY"` and a URL, for
example:

```json
{
  "id": "a1b2c3d4e5f6478899aabbccddeeff00",
  "name": "demo",
  "repository_url": "https://github.com/your-user/your-fastapi-demo",
  "status": "READY",
  "url": "http://localhost:49152",
  "image": "poc-project:a1b2c3d4e5f6478899aabbccddeeff00"
}
```

The returned URL uses a local `kubectl port-forward`, so open it on the same
machine/environment where the API is running. The API reports Git, image-build,
and Kubernetes errors as HTTP `502` details.

## Example app

[`examples/fastapi-demo/`](examples/fastapi-demo/) contains a small FastAPI
app and Dockerfile that can be used as a deployment target. Publish that
directory as its own Git repository, then use its URL in the request above.
