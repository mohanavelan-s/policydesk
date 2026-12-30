"""Database-backed job queue with deduplication, stale-lock recovery, and backoff."""

import hashlib
import json
from collections.abc import Callable
from dataclasses import dataclass

from app.db import Database

STALE_SECONDS = 300


@dataclass(frozen=True)
class Job:
    id: int
    tenant_id: str
    kind: str
    payload: dict
    attempts: int


class JobQueue:
    def __init__(self, db: Database, clock: Callable[[], float]):
        self.db = db
        self.clock = clock

    def enqueue(self, tenant_id: str, kind: str, payload: dict) -> tuple[int, bool]:
        """Enqueue work once per (tenant, kind, payload); returns (job_id, was_new)."""
        encoded = json.dumps(payload, sort_keys=True)
        dedupe_key = hashlib.sha256(f"{kind}:{encoded}".encode()).hexdigest()
        with self.db.session(write=True) as conn:
            inserted = conn.execute(
                "INSERT INTO jobs (tenant_id, kind, payload, dedupe_key) VALUES (?, ?, ?, ?) "
                "ON CONFLICT (tenant_id, dedupe_key) DO NOTHING",
                (tenant_id, kind, encoded, dedupe_key),
            ).rowcount
            conn.execute(
                "UPDATE jobs SET status = 'queued', attempts = 0, run_after = 0 "
                "WHERE tenant_id = ? AND dedupe_key = ? AND status IN ('done', 'dead')",
                (tenant_id, dedupe_key),
            )
            row = conn.execute(
                "SELECT id FROM jobs WHERE tenant_id = ? AND dedupe_key = ?",
                (tenant_id, dedupe_key),
            ).fetchone()
        return row["id"], bool(inserted)

    def claim(self) -> Job | None:
        """Atomically claim one ready job and reclaim stale locks from crashed workers."""
        now = self.clock()
        with self.db.session(write=True) as conn:
            conn.execute(
                "UPDATE jobs SET status = CASE WHEN attempts >= max_attempts THEN 'dead' "
                "ELSE 'queued' END WHERE status = 'running' AND locked_at < ?",
                (now - STALE_SECONDS,),
            )
            row = conn.execute(
                "SELECT * FROM jobs WHERE status = 'queued' AND run_after <= ? "
                "ORDER BY id LIMIT 1",
                (now,),
            ).fetchone()
            if row is None:
                return None
            conn.execute(
                "UPDATE jobs SET status = 'running', attempts = attempts + 1, locked_at = ? "
                "WHERE id = ?",
                (now, row["id"]),
            )
        return Job(
            row["id"],
            row["tenant_id"],
            row["kind"],
            json.loads(row["payload"]),
            row["attempts"] + 1,
        )

    def complete(self, job_id: int) -> None:
        with self.db.session(write=True) as conn:
            conn.execute(
                "UPDATE jobs SET status = 'done', last_error = '' WHERE id = ?", (job_id,)
            )

    def fail(self, job_id: int, error: str) -> str:
        """Schedule retry with exponential backoff, or mark dead after max_attempts."""
        with self.db.session(write=True) as conn:
            row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
            status = "dead" if row["attempts"] >= row["max_attempts"] else "queued"
            next_run = self.clock() + 5 * (2 ** row["attempts"])
            conn.execute(
                "UPDATE jobs SET status = ?, run_after = ?, last_error = ? WHERE id = ?",
                (status, next_run, error[:200], job_id),
            )
        return status
