"""RabbitMQ worker for the distributed-systems example.

Ack after work, bounded prefetch, poison-message rejection, delivery-limit
dead-lettering, exponential backoff between redeliveries, and a graceful
SIGTERM/SIGINT drain. The queue topology is declared here as well as in the
producer so the worker can start first.
"""

from __future__ import annotations

import json
import os
import signal
import sys
import threading
import time
from typing import Any

import pika

RABBIT = os.environ.get("RABBIT_HOST", "rabbitmq")
RABBIT_PORT = int(os.environ.get("RABBIT_PORT", "5672"))
PREFETCH = int(os.environ.get("WORKER_PREFETCH", "10"))
CONNECT_ATTEMPTS = int(os.environ.get("WORKER_CONNECT_ATTEMPTS", "30"))
MAX_BACKOFF_S = float(os.environ.get("WORKER_MAX_BACKOFF_S", "5"))

TOPOLOGY = {
    "queue": "jobs",
    "dlq": "jobs-dlq",
    "exchange": "dlx",
    "routing_key": "jobs",
    "delivery_limit": 5,
    "max_length": 100_000,
}

seen: set[str] = set()  # prod: Redis/Postgres with TTL — topics/014-idempotency.md


def _delivery_count(props: Any) -> int:
    headers = getattr(props, "headers", None) or {}
    value = headers.get("x-delivery-count", 0)
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def process_message(
    ch: Any,
    method: Any,
    props: Any,
    body: bytes,
    *,
    seen_jobs: set[str] | None = None,
    sleep=time.sleep,
    log=print,
) -> str:
    """Handle one delivery. Returns a short outcome string for tests/logs."""

    seen_jobs = seen if seen_jobs is None else seen_jobs
    try:
        msg = json.loads(body)
        if not isinstance(msg, dict):
            raise ValueError("message is not an object")
        job_id = msg["job_id"]
        if not isinstance(job_id, str) or not job_id:
            raise ValueError("job_id must be a non-empty string")
    except Exception as exc:  # noqa: BLE001 — malformed input is poison
        ch.basic_reject(method.delivery_tag, requeue=False)
        log(f"reject malformed -> DLQ: {type(exc).__name__}")
        return "rejected"

    if job_id in seen_jobs:
        ch.basic_ack(method.delivery_tag)
        log(f"job {job_id} duplicate -> ack")
        return "duplicate"

    if msg.get("fail"):
        delivery = _delivery_count(props)
        # Back off before requeue so a failing job does not hot-loop. The
        # quorum queue's x-delivery-limit eventually dead-letters it.
        delay = min(2 ** min(delivery + 1, 5), MAX_BACKOFF_S)
        log(
            f"job {job_id} simulated failure (delivery {delivery}); "
            f"backoff {delay:.0f}s then requeue (limit {TOPOLOGY['delivery_limit']})"
        )
        sleep(delay)
        ch.basic_nack(method.delivery_tag, requeue=True)
        return "retry"

    try:
        time.sleep(0.05)  # simulate work; replace with the real side effect
        seen_jobs.add(job_id)
        ch.basic_ack(method.delivery_tag)  # ack AFTER the work
        log(f"job {job_id} done")
        return "done"
    except Exception:  # noqa: BLE001 — requeue transient worker failures
        ch.basic_nack(method.delivery_tag, requeue=True)
        log(f"job {job_id} failed; requeued")
        return "retry"


def install_signal_handlers(conn: Any, ch: Any) -> threading.Event:
    stopping = threading.Event()

    def stop(signum: int, _frame: Any) -> None:
        if stopping.is_set():
            return
        stopping.set()
        print(f"signal {signum}: draining worker", flush=True)
        try:
            conn.add_callback_threadsafe(ch.stop_consuming)
        except Exception:  # noqa: BLE001 — connection may already be closed
            pass

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    return stopping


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
            "x-queue-type": "quorum",
            "x-delivery-limit": TOPOLOGY["delivery_limit"],
            "x-dead-letter-exchange": TOPOLOGY["exchange"],
            "x-dead-letter-routing-key": TOPOLOGY["routing_key"],
            "x-max-length": TOPOLOGY["max_length"],
        },
    )


def connect(attempts: int = CONNECT_ATTEMPTS) -> pika.BlockingConnection:
    for attempt in range(1, attempts + 1):
        try:
            return pika.BlockingConnection(
                pika.ConnectionParameters(
                    host=RABBIT,
                    port=RABBIT_PORT,
                    heartbeat=30,
                    blocked_connection_timeout=15,
                )
            )
        except Exception as exc:  # noqa: BLE001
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


def main() -> int:
    try:
        conn = connect()
    except Exception as exc:  # noqa: BLE001
        print(f"could not connect to broker: {type(exc).__name__}", flush=True)
        return 1

    ch = conn.channel()
    declare_topology(ch)
    ch.basic_qos(prefetch_count=PREFETCH)  # bounded in-flight per worker
    ch.basic_consume(
        queue=TOPOLOGY["queue"],
        on_message_callback=process_message,
        auto_ack=False,
    )
    install_signal_handlers(conn, ch)
    print(f"worker consuming (prefetch={PREFETCH})", flush=True)
    try:
        ch.start_consuming()
    except KeyboardInterrupt:
        print("interrupt received; shutting down", flush=True)
    finally:
        try:
            if ch.is_open:
                ch.close()
            if conn.is_open:
                conn.close()
        except Exception as exc:  # noqa: BLE001 — shutdown must not raise
            print(f"error closing channel/connection: {type(exc).__name__}", flush=True)
    print("worker stopped cleanly", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
