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

Production notes: swap the in-memory idempotency store for Postgres/Redis (`topics/014-idempotency.md`); run behind Nginx with `X-Accel-Buffering: no` if streaming; add alerts on `http_requests_total{status=~"5.."}` and p99 latency (`topics/061-metrics.md`).
