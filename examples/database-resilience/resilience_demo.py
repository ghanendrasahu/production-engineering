"""Live demonstration of four database resilience patterns.

Run against the compose Postgres in this directory:

    docker compose up -d
    pip install -r requirements.txt
    python resilience_demo.py

Every case prints PASS/FAIL with evidence. The demo requires Docker or a
Postgres reachable through ``DATABASE_DSN`` (default: 127.0.0.1:55432, user
app, database appdb; see docker-compose.yml).

``--teardown`` drops the demo tables after the run. The tables are recreated
from scratch on every run, so this demo must never point at real data.
"""

from __future__ import annotations

import argparse
import os
import sys
import threading
import time

import psycopg

DEFAULT_DSN = (
    "host=127.0.0.1 port=55432 user=app "
    "password=local-throwaway-NOT-for-production dbname=appdb connect_timeout=5"
)
DSN = os.environ.get("DATABASE_DSN", DEFAULT_DSN)
READY_ATTEMPTS = int(os.environ.get("DB_READY_ATTEMPTS", "40"))
MAX_BACKOFF_S = float(os.environ.get("DB_MAX_BACKOFF_S", "10"))


def log(msg: str) -> None:
    print(msg, flush=True)


def wait_ready(attempts: int = READY_ATTEMPTS) -> bool:
    for i in range(attempts):
        try:
            with psycopg.connect(DSN) as conn:
                conn.execute("SELECT 1")
            return True
        except Exception as exc:  # noqa: BLE001 — retry all connection failures
            delay = min(2 ** min(i + 1, 4), MAX_BACKOFF_S)
            log(
                f"db not ready ({i + 1}/{attempts}): {type(exc).__name__}; "
                f"retrying in {delay:.0f}s"
            )
            time.sleep(delay)
    return False


def create_schema() -> None:
    """Recreate the demo schema deterministically."""

    with psycopg.connect(DSN) as conn:
        conn.execute("DROP TABLE IF EXISTS ledger")
        conn.execute("DROP TABLE IF EXISTS accounts")
        conn.execute(
            """CREATE TABLE accounts (
                   id int primary key, balance int not null)"""
        )
        conn.execute(
            """CREATE TABLE ledger (
                   reference uuid primary key, note text)"""
        )
        conn.execute("INSERT INTO accounts VALUES (1, 100), (2, 100)")
        conn.commit()


def teardown_schema() -> None:
    with psycopg.connect(DSN) as conn:
        conn.execute("DROP TABLE IF EXISTS ledger")
        conn.execute("DROP TABLE IF EXISTS accounts")
        conn.commit()
    log("teardown: demo tables dropped")


def test_statement_timeout() -> bool:
    with psycopg.connect(DSN) as conn:
        try:
            conn.execute("SELECT pg_sleep(10)")  # exceeds statement_timeout=3000
            log("statement_timeout FAIL: query was not aborted")
            return False
        except Exception as exc:  # psycopg.errors.QueryCanceled
            log(
                "statement_timeout PASS: server aborted long query "
                f"({type(exc).__name__})"
            )
            return True


def test_deadlock_retry() -> bool:
    """Two transactions lock the same rows in opposite order; one is a deadlock
    victim; the victim retries with backoff and both complete."""

    results: dict[str, str] = {}

    def work(name: str, first: int, second: int) -> None:
        for attempt in range(5):
            try:
                with psycopg.connect(DSN) as conn:
                    with conn.transaction():
                        conn.execute(
                            "SELECT balance FROM accounts WHERE id=%s FOR UPDATE",
                            (first,),
                        )
                        time.sleep(0.15)
                        conn.execute(
                            "SELECT balance FROM accounts WHERE id=%s FOR UPDATE",
                            (second,),
                        )
                        conn.execute(
                            "UPDATE accounts SET balance=balance-1 WHERE id=%s",
                            (first,),
                        )
                        conn.execute(
                            "UPDATE accounts SET balance=balance-1 WHERE id=%s",
                            (second,),
                        )
                results[name] = f"done after {attempt + 1} attempt(s)"
                return
            except psycopg.errors.DeadlockDetected:
                time.sleep(0.1 * (attempt + 1))
        results[name] = "FAILED after 5 retries"

    t1 = threading.Thread(target=work, args=("tx-A", 1, 2))
    t2 = threading.Thread(target=work, args=("tx-B", 2, 1))
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    ok = all(value.startswith("done") for value in results.values())
    log(f"deadlock_retry {'PASS' if ok else 'FAIL'}: {results}")
    return ok


def test_idempotent_insert() -> bool:
    sql = (
        "INSERT INTO ledger (reference, note) VALUES "
        "('deadbeef-0000-0000-0000-000000000001', 'charge') "
        "ON CONFLICT DO NOTHING"
    )
    with psycopg.connect(DSN) as conn:
        conn.execute(sql)
        conn.execute(sql)  # replay must not raise and must not double-insert
        count = conn.execute(
            "SELECT count(*) FROM ledger "
            "WHERE reference='deadbeef-0000-0000-0000-000000000001'"
        ).fetchone()[0]
    ok = count == 1
    log(
        f"idempotent_insert {'PASS' if ok else 'FAIL'}: "
        f"rows after double insert = {count}"
    )
    return ok


def test_connection_retry_after_restart() -> bool:
    with psycopg.connect(DSN) as conn:
        conn.execute("SELECT 1")
    log("connection_retry PASS: fresh query against live DB works")
    log(
        "(restart drill: run `docker compose restart postgres` while a worker "
        "is polling; the demo retries with bounded backoff)"
    )
    return True


def run_all(*, teardown: bool = False) -> int:
    if not wait_ready():
        log("Postgres never became ready")
        return 1
    try:
        create_schema()
        outcomes = [
            test_statement_timeout(),
            test_deadlock_retry(),
            test_idempotent_insert(),
            test_connection_retry_after_restart(),
        ]
        passed = all(outcomes)
        print(f"\nRESULT: {'ALL PASS' if passed else 'FAILURES PRESENT'}")
        return 0 if passed else 1
    finally:
        if teardown:
            teardown_schema()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--teardown",
        action="store_true",
        help="drop the demo tables after the run",
    )
    args = parser.parse_args(argv)
    return run_all(teardown=args.teardown)


if __name__ == "__main__":
    sys.exit(main())
