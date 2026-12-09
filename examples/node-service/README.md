# Example: Zero-Dependency Node.js Production Service

A complete, runnable Node.js port of a representative FastAPI subset. It uses
only the Node.js standard library, so it has no npm dependencies and no
`node_modules` directory.

## Why Node.js

Node.js was chosen over Go because this repository already ships Python and
Docker examples, Node 22 is available on standard GitHub-hosted runners, and a
zero-dependency service can demonstrate the same production controls without a
package registry, lockfile, or framework. Go would also work; nothing here
depends on Node-specific behavior beyond the built-in HTTP server.

## What It Demonstrates

| Control | Endpoint / implementation |
|---|---|
| Liveness | `GET /healthz` — process is up; no dependency calls |
| Readiness | `GET /readyz` — dependency check with timeout; 503 while draining |
| Metrics | `GET /metrics` — Prometheus text, bounded route labels |
| Idempotency | `POST /echo` with `Idempotency-Key`; bounded in-memory replay store |
| Request limits | `MAX_BODY_BYTES` (default 1 MiB) → 413 |
| Deadline | `REQUEST_TIMEOUT_MS` → 503 if a handler does not finish |
| Structured logging | one JSON object per line with `X-Request-Id` |
| Graceful shutdown | SIGTERM/SIGINT flips readiness, stops accepting, closes |
| Least privilege | container runs as `node`, no shell install, no npm |

The idempotency store is deliberately bounded (`MAX_IDEMPOTENCY_ENTRIES`,
default 10,000). In production, use a database or Redis with a TTL and make the
write and the side effect atomic (`topics/014-idempotency.md`).

## Run Locally

```bash
cd examples/node-service
node server.js
```

In another shell:

```bash
curl localhost:8080/healthz
curl localhost:8080/readyz
curl localhost:8080/metrics
curl -X POST localhost:8080/echo \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-key-1' \
  -d '{"text":"hello"}'
curl -X POST localhost:8080/echo \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-key-1' \
  -d '{"text":"hello"}'   # replay: same body, Idempotency-Replayed: true
```

Configuration (environment variables):

| Variable | Default | Purpose |
|---|---|---|
| `HOST` | `0.0.0.0` | bind address |
| `PORT` | `8080` | listen port |
| `APP_ENV` | `dev` | log/env label |
| `MAX_BODY_BYTES` | `1048576` | request body limit |
| `MAX_IDEMPOTENCY_ENTRIES` | `10000` | bounded replay store |
| `REQUEST_TIMEOUT_MS` | `5000` | per-request deadline |
| `SHUTDOWN_GRACE_MS` | `10000` | force-exit deadline |

## Test

No install step is required:

```bash
npm test          # or: node --test test/
```

The tests start a real HTTP server on an ephemeral port and exercise health,
readiness failure, metrics labels, idempotency, invalid input, 404s, and
draining behavior. They do not call external services.

## Docker

```bash
docker build -t node-example .
docker run --rm -p 127.0.0.1:8080:8080 node-example
```

The base image is pinned by tag **and multi-architecture digest**. The
container runs as the non-root `node` user and has a Docker healthcheck against
`/healthz`.

## Capacity Assumptions

- One Node process handles many concurrent connections, but this demo is not a
  benchmark. Throughput depends on CPU, payload size, and logging volume.
- The in-memory idempotency store is per process and bounded; it is not shared
  across replicas.
- `REQUEST_TIMEOUT_MS` is a per-request deadline, not a queueing or upstream
  timeout budget. Set upstream timeouts to match your SLO.
- The readiness probe is only as good as the dependency check you wire in; the
  default demo check is always ready.
- This example does not include TLS termination, authentication, or rate
  limiting. Put it behind your normal edge controls.
