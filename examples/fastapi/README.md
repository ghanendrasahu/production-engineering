# Example: FastAPI Production Skeleton

Minimal-but-real FastAPI service demonstrating the controls the skill mandates: lifespan-managed resources, separate liveness/readiness, structured JSON logs, Prometheus metrics with bounded labels, request-size limits, pydantic-settings config, and an idempotent mutation endpoint.

## Layout

```
fastapi/
├── README.md
├── app.py          # the service
├── requirements.txt
└── .env.example
```

## Behavior worth reviewing

- `GET /healthz` is **liveness only** — it never touches the database.
- `GET /readyz` is **readiness** — bounded SQLite probe (1s timeout) and 503
  while draining after shutdown starts. Replace the probe with your real
  dependency ping in production.
- Oversized bodies (>1 MiB by default) are rejected with 413 at the boundary.
- Request logs are JSON (`structlog`) with a validated/generated `X-Request-Id`;
  metrics use the resolved route template, not raw paths.
- The idempotency store is deliberately bounded to 10,000 entries to
  demonstrate that caches need limits as well as TTLs in production.

## Run

```bash
cd examples/fastapi
pip install -r requirements.txt
export APP_ENV=dev            # in prod: APP_ENV=prod DATABASE_URL=postgresql+asyncpg://...
uvicorn app:app --port 8000
curl localhost:8000/healthz
curl localhost:8000/readyz
open localhost:8000/metrics   # Prometheus exposition
curl -X POST localhost:8000/echo -H 'Idempotency-Key: abc123' -H 'Content-Type: application/json' -d '{"text":"hi"}'
curl -X POST localhost:8000/echo -H 'Idempotency-Key: abc123' -H 'Content-Type: application/json' -d '{"text":"hi"}'   # same response, no side effect twice
```

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `APP_NAME` | `notes-example` | service/log label |
| `APP_ENV` | `dev` | environment label |
| `DATABASE_URL` | `sqlite+aiosqlite:///./example.db` | demo readiness dependency |
| `MAX_INFLIGHT` | `16` | admitted in-flight work (documented bound) |
| `READINESS_TIMEOUT_S` | `1.0` | readiness probe deadline |
| `REQUEST_TIMEOUT_S` | `5.0` | per-request deadline → 504 |
| `MAX_REQUEST_BYTES` | `1048576` | declared body limit → 413 |

## Tests

```bash
python -m pip install -r requirements.txt "pytest>=8,<9" "httpx>=0.27"
pytest tests/test_examples.py -q
```

The tests exercise liveness/readiness degradation, request-size rejection,
bounded metric labels, idempotent replay, and validation errors. They are
in-process and do not need a network or database server.

## Docker

```bash
docker compose up --build
curl 127.0.0.1:8000/healthz
curl 127.0.0.1:8000/readyz
```

The image is pinned by tag and digest, runs as a non-root user, drops Linux
capabilities, uses a read-only root filesystem with a `/tmp` tmpfs, and has a
healthcheck. The SQLite demo path points at `/tmp` so a read-only root works.

Production notes: swap the in-memory idempotency store for Postgres/Redis (`topics/014-idempotency.md`); run behind Nginx with `X-Accel-Buffering: no` if streaming; add alerts on `http_requests_total{status=~"5.."}` and p99 latency (`topics/061-metrics.md`). The declared-body limit is a boundary check, not a replacement for an ingress body cap; chunked bodies still need a proxy limit.
