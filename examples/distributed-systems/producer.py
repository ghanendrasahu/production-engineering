"""RabbitMQ producer for the distributed-systems example.

The HTTP process is deliberately small: declare a durable quorum queue with a
dead-letter exchange, then publish persistent jobs. A process-wide lock guards
the blocking Pika channel because FastAPI runs sync endpoints in a thread pool.
"""

from __future__ import annotations

import json
import os
import threading
import time
import uuid
from contextlib import asynccontextmanager
from typing import Any

import pika
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

RABBIT = os.environ.get("RABBIT_HOST", "rabbitmq")
RABBIT_PORT = int(os.environ.get("RABBIT_PORT", "5672"))
CONNECT_ATTEMPTS = int(os.environ.get("RABBIT_CONNECT_ATTEMPTS", "30"))
MAX_BACKOFF_S = float(os.environ.get("RABBIT_MAX_BACKOFF_S", "10"))

TOPOLOGY = {
    "queue": "jobs",
    "dlq": "jobs-dlq",
    "exchange": "dlx",
    "routing_key": "jobs",
    "delivery_limit": 5,
    "max_length": 100_000,
}

_publish_lock = threading.Lock()
_conn: pika.BlockingConnection | None = None
_ch: pika.adapters.blocking_connection.BlockingChannel | None = None


def connect(
    host: str = RABBIT,
    port: int = RABBIT_PORT,
    attempts: int = CONNECT_ATTEMPTS,
) -> pika.BlockingConnection:
    """Connect with bounded exponential backoff instead of a fixed sleep."""

    for attempt in range(1, attempts + 1):
        try:
            return pika.BlockingConnection(
                pika.ConnectionParameters(
                    host=host,
                    port=port,
                    heartbeat=30,
                    blocked_connection_timeout=15,
                )
            )
        except Exception as exc:  # pika raises several connection types
            if attempt == attempts:
                raise
            delay = min(2**attempt, MAX_BACKOFF_S)
            print(
                f"broker not ready (attempt {attempt}/{attempts}): "
                f"{type(exc).__name__}; retrying in {delay:.0f}s",
                flush=True,
            )
            time.sleep(delay)
    raise RuntimeError("unreachable")


def declare_topology(ch: Any) -> None:
    ch.exchange_declare(
        exchange=TOPOLOGY["exchange"], exchange_type="direct", durable=True
    )
    ch.queue_declare(queue=TOPOLOGY["dlq"], durable=True)
    ch.queue_bind(
        queue=TOPOLOGY["dlq"],
        exchange=TOPOLOGY["exchange"],
        routing_key=TOPOLOGY["routing_key"],
    )
    ch.queue_declare(
        queue=TOPOLOGY["queue"],
        durable=True,
        arguments={
            # Quorum queues support x-delivery-limit and survive broker restart.
            "x-queue-type": "quorum",
            "x-delivery-limit": TOPOLOGY["delivery_limit"],
            "x-dead-letter-exchange": TOPOLOGY["exchange"],
            "x-dead-letter-routing-key": TOPOLOGY["routing_key"],
            "x-max-length": TOPOLOGY["max_length"],
        },
    )


def publish_jobs(ch: Any, count: int, *, fail: bool = False) -> int:
    """Publish ``count`` persistent jobs. The caller holds the publish lock."""

    for _ in range(count):
        body = {"job_id": uuid.uuid4().hex}
        if fail:
            body["fail"] = True
        ch.basic_publish(
            exchange="",
            routing_key=TOPOLOGY["queue"],
            body=json.dumps(body).encode(),
            properties=pika.BasicProperties(delivery_mode=2),
        )
    return count


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _conn, _ch
    _conn = connect()
    _ch = _conn.channel()
    declare_topology(_ch)
    yield
    try:
        if _conn and _conn.is_open:
            _conn.close()
    except Exception as exc:  # noqa: BLE001 — shutdown must not raise
        print(f"error closing broker connection: {type(exc).__name__}", flush=True)
    _conn, _ch = None, None


app = FastAPI(title="jobs-producer", lifespan=lifespan)


class Job(BaseModel):
    n: int = Field(ge=1, le=10_000)


def _require_channel() -> Any:
    if _ch is None or not _ch.is_open:
        raise HTTPException(status_code=503, detail="broker connection not ready")
    return _ch


@app.post("/enqueue", status_code=202)
def enqueue(job: Job):
    with _publish_lock:
        count = publish_jobs(_require_channel(), job.n)
    return {"enqueued": count}


@app.post("/fail", status_code=202)
def fail():
    with _publish_lock:
        count = publish_jobs(_require_channel(), 1, fail=True)
    return {"enqueued": count, "kind": "failing"}


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.get("/readyz")
def readyz():
    if _ch is None or not _ch.is_open:
        raise HTTPException(
            status_code=503,
            detail={"status": "not_ready", "checks": {"broker": "error"}},
        )
    return {"status": "ready", "checks": {"broker": "ok"}}
