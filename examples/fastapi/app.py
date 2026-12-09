import asyncio
import secrets
import sqlite3
import time
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI, Header, HTTPException, Request
from prometheus_client import Counter, Histogram, make_asgi_app
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings
from starlette.responses import JSONResponse

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ]
)
log = structlog.get_logger()


class Settings(BaseSettings):
    app_name: str = "notes-example"
    app_env: str = "dev"
    database_url: str = "sqlite+aiosqlite:///./example.db"
    max_inflight: int = 16
    readiness_timeout_s: float = 1.0
    request_timeout_s: float = 5.0
    max_request_bytes: int = 1_048_576


settings = Settings()
REQUESTS = Counter("http_requests_total", "requests", ["route", "status"])
LATENCY = Histogram("http_request_seconds", "latency", ["route"])

# Bounded in-memory idempotency demo store. Prod: Postgres/Redis with TTL —
# see topics/014-idempotency.md. The bound is deliberate: an unbounded cache is
# a memory leak with extra steps.
MAX_IDEMPOTENCY_ENTRIES = 10_000
_idempotency_store: dict[str, dict] = {}


class EchoIn(BaseModel):
    text: str = Field(min_length=1, max_length=4000)


class ServiceState:
    shutting_down: bool = False


state = ServiceState()


def check_database(timeout_s: float = 1.0) -> None:
    """Bounded readiness probe for the demo's SQLite dependency.

    Replace this with a real driver ping (Postgres/Redis) in a real service —
    keep the timeout short and never do unbounded work in a probe.
    """
    if not settings.database_url.startswith("sqlite"):
        raise RuntimeError(
            "demo readiness probe supports SQLite only; wire your real dependency"
        )
    path = settings.database_url.split("///", 1)[-1]
    conn = sqlite3.connect(path or ":memory:", timeout=timeout_s)
    try:
        conn.execute("SELECT 1").fetchone()
    finally:
        conn.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    state.shutting_down = False
    log.info("startup", app=settings.app_name, env=settings.app_env)
    yield
    # Uvicorn stops accepting new connections before this runs; flipping the
    # readiness flag lets load balancers drain in-flight work.
    state.shutting_down = True
    log.info("shutdown", app=settings.app_name)


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.mount("/metrics", make_asgi_app())


@app.middleware("http")
async def observe(request: Request, call_next):
    start = time.perf_counter()
    trace_id = request.headers.get("x-request-id", "")
    if not trace_id or len(trace_id) > 128 or not trace_id.isascii():
        trace_id = secrets.token_hex(8)

    content_length = request.headers.get("content-length")
    if content_length and content_length.isdigit():
        if int(content_length) > settings.max_request_bytes:
            return _reject_oversized(request, trace_id)

    log.info(
        "request_in",
        trace_id=trace_id,
        path=request.url.path,
        method=request.method,
    )
    try:
        response = await asyncio.wait_for(
            call_next(request), timeout=settings.request_timeout_s
        )
    except asyncio.TimeoutError:
        response = JSONResponse(
            status_code=504,
            content={"detail": "request deadline exceeded"},
            headers={"X-Request-Id": trace_id},
        )
        log.warning(
            "request_timeout",
            trace_id=trace_id,
            path=request.url.path,
            timeout_s=settings.request_timeout_s,
        )
    dur = time.perf_counter() - start

    # Use the resolved route template, not the raw path, to keep metric label
    # cardinality bounded (raw paths contain IDs and user input).
    route = request.scope.get("route")
    route_path = (
        "<timeout>" if response.status_code == 504 else getattr(route, "path", request.url.path)
    )
    LATENCY.labels(route=route_path).observe(dur)
    REQUESTS.labels(route=route_path, status=response.status_code).inc()
    response.headers["X-Request-Id"] = trace_id
    if not request.url.path.startswith(("/metrics", "/healthz", "/readyz")):
        log.info(
            "request_out",
            trace_id=trace_id,
            status=response.status_code,
            duration_ms=round(dur * 1000, 1),
        )
    return response


def _reject_oversized(request: Request, trace_id: str) -> JSONResponse:
    response = JSONResponse(
        status_code=413,
        content={"detail": "request body too large"},
        headers={"X-Request-Id": trace_id},
    )
    REQUESTS.labels(route="<rejected>", status=413).inc()
    log.warning("request_too_large", trace_id=trace_id, path=request.url.path)
    return response


@app.get("/healthz")
async def healthz():
    # Liveness: process is up. Never depend on external systems here.
    return {"status": "ok"}


@app.get("/readyz")
async def readyz():
    # Readiness: dependencies are usable AND the process is not draining.
    if state.shutting_down:
        raise HTTPException(
            status_code=503,
            detail={"status": "not_ready", "reason": "shutting_down"},
        )
    try:
        await asyncio.wait_for(
            asyncio.to_thread(check_database, settings.readiness_timeout_s),
            timeout=settings.readiness_timeout_s,
        )
    except Exception as exc:  # noqa: BLE001 — probe must degrade, not crash
        log.warning("readiness_failed", error=type(exc).__name__)
        raise HTTPException(
            status_code=503,
            detail={"status": "not_ready", "checks": {"database": "error"}},
        ) from exc
    return {"status": "ready", "checks": {"database": "ok"}}


@app.post("/echo")
async def echo(
    payload: EchoIn, idempotency_key: str = Header(..., min_length=8, max_length=200)
):
    if idempotency_key in _idempotency_store:
        return _idempotency_store[
            idempotency_key
        ]  # replay stored response; no double side effect
    if len(_idempotency_store) >= MAX_IDEMPOTENCY_ENTRIES:
        _idempotency_store.pop(next(iter(_idempotency_store)))  # bounded demo store
    result = {"echo": payload.text[::-1], "idempotency_key": idempotency_key}
    _idempotency_store[idempotency_key] = (
        result  # prod: INSERT ... ON CONFLICT in same tx as side effect
    )
    return result
