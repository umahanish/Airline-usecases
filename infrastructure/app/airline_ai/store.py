"""The stores behind the services: Redis (event stream, online features, gateway counters and cache)
and PostgreSQL (claims, approvals, forecasts, audit events).

Each store has an in-memory stand-in, used when no URL is set (unit tests, a quick laptop run), so
every service can start on its own. The stand-ins are not shared between processes.
"""

from __future__ import annotations

import json
import threading
import time
from typing import Any

SCHEMA = """
CREATE TABLE IF NOT EXISTS claims (
    id           BIGSERIAL PRIMARY KEY,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    session_id   TEXT NOT NULL,
    flight_id    TEXT,
    category     TEXT NOT NULL,
    priority     TEXT NOT NULL,
    summary      TEXT NOT NULL,          -- redacted: no e-mail, phone, card or passport numbers
    status       TEXT NOT NULL DEFAULT 'pending_review',
    reviewer     TEXT,
    decided_at   TIMESTAMPTZ
);
CREATE TABLE IF NOT EXISTS noshow_forecast (
    run_at             TIMESTAMPTZ NOT NULL DEFAULT now(),
    flight_id          TEXT NOT NULL,
    bookings           INTEGER NOT NULL,
    expected_no_shows  NUMERIC(6,2) NOT NULL,
    overbook_seats     INTEGER NOT NULL,
    meals_to_load      INTEGER NOT NULL,
    model_version      INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS agent_events (
    ts          TIMESTAMPTZ NOT NULL DEFAULT now(),
    session_id  TEXT NOT NULL,
    intent      TEXT NOT NULL,
    tools       TEXT NOT NULL,
    handed_off  BOOLEAN NOT NULL
);
"""


# --------------------------------------------------------------------------------------------
# Redis, or a stand-in with the few calls the services use
# --------------------------------------------------------------------------------------------
class MemoryRedis:
    def __init__(self) -> None:
        self.kv: dict[str, Any] = {}
        self.streams: dict[str, list[tuple[str, dict[str, str]]]] = {}
        self.lock = threading.Lock()

    def ping(self) -> bool:
        return True

    def get(self, key: str) -> Any:
        return self.kv.get(key)

    def set(self, key: str, value: Any, **_options: Any) -> None:  # expiry is ignored in memory
        self.kv[key] = value

    def incrby(self, key: str, amount: int) -> int:
        with self.lock:
            self.kv[key] = int(self.kv.get(key, 0)) + amount
            return self.kv[key]

    def expire(self, *_args: Any) -> None:  # expiry is ignored in memory
        return None

    def scan_iter(self, match: str) -> list[str]:
        prefix = match.rstrip("*")
        with self.lock:
            return [k for k in self.kv.copy() if k.startswith(prefix)]

    def xadd(self, stream: str, fields: dict[str, str], **_options: Any) -> str:  # no length cap in memory
        with self.lock:
            entries = self.streams.setdefault(stream, [])
            entry_id = f"{int(time.time() * 1000)}-{len(entries)}"
            entries.append((entry_id, fields))
            return entry_id

    def xlen(self, stream: str) -> int:
        return len(self.streams.get(stream, []))


def redis_client(url: str) -> Any:
    if not url:
        return MemoryRedis()
    import os
    import tempfile

    import redis  # the package is in requirements.txt

    kwargs: dict[str, Any] = {}
    pem = os.getenv("REDIS_CA_PEM", "")
    if pem and url.startswith("rediss://"):
        # Memorystore signs its TLS certificate with its own CA: trust exactly that CA, nothing more.
        with tempfile.NamedTemporaryFile("w", suffix=".pem", delete=False) as fh:
            fh.write(pem)
        kwargs["ssl_ca_certs"] = fh.name
    return redis.Redis.from_url(url, decode_responses=True, socket_timeout=10, health_check_interval=30, **kwargs)


def get_json(r: Any, key: str) -> Any:
    raw = r.get(key)
    return json.loads(raw) if raw else None


def set_json(r: Any, key: str, value: Any, ttl_s: int = 86400) -> None:
    r.set(key, json.dumps(value), ex=ttl_s)


# --------------------------------------------------------------------------------------------
# PostgreSQL, or a stand-in that keeps rows in lists
# --------------------------------------------------------------------------------------------
class MemoryDB:
    def __init__(self) -> None:
        self.tables: dict[str, list[dict[str, Any]]] = {"claims": [], "noshow_forecast": [], "agent_events": []}
        self.lock = threading.Lock()

    def ping(self) -> bool:
        return True

    def insert(self, table: str, row: dict[str, Any]) -> int:
        with self.lock:
            rows = self.tables[table]
            row = {"id": len(rows) + 1, "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **row}
            if table == "claims":
                row.setdefault("status", "pending_review")
            rows.append(row)
            return row["id"]

    def select(self, table: str, where: dict[str, Any] | None = None, limit: int = 50) -> list[dict[str, Any]]:
        rows = [r for r in self.tables[table] if all(r.get(k) == v for k, v in (where or {}).items())]
        return list(reversed(rows))[:limit]

    def update_claim(self, claim_id: int, status: str, reviewer: str) -> bool:
        for r in self.tables["claims"]:
            if r["id"] == claim_id and r["status"] == "pending_review":
                r.update(status=status, reviewer=reviewer, decided_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
                return True
        return False


ALLOWED_COLUMNS = {
    "claims": {"session_id", "flight_id", "category", "priority", "summary"},
    "noshow_forecast": {"flight_id", "bookings", "expected_no_shows", "overbook_seats", "meals_to_load", "model_version"},
    "agent_events": {"session_id", "intent", "tools", "handed_off"},
}


ORDER_BY = {"claims": "id", "noshow_forecast": "run_at", "agent_events": "ts"}


class PostgresDB:
    """Composed SQL only: names are quoted identifiers from ALLOWED_COLUMNS, values are bound parameters."""

    def __init__(self, url: str) -> None:
        import psycopg
        from psycopg import sql

        self.psycopg = psycopg
        self.sql = sql
        self.url = url
        with self._conn() as conn:
            conn.execute(SCHEMA)

    def _conn(self) -> Any:
        return self.psycopg.connect(self.url, autocommit=True, connect_timeout=5)

    def ping(self) -> bool:
        with self._conn() as conn:
            return conn.execute("SELECT 1").fetchone()[0] == 1

    def insert(self, table: str, row: dict[str, Any]) -> int:
        if table not in ALLOWED_COLUMNS:
            raise ValueError("unknown table")
        cols = [c for c in row if c in ALLOWED_COLUMNS[table]]
        if len(cols) != len(row):
            raise ValueError(f"unknown columns for {table}")
        sql = self.sql
        query = sql.SQL("INSERT INTO {} ({}) VALUES ({})").format(
            sql.Identifier(table),
            sql.SQL(", ").join(sql.Identifier(c) for c in cols),
            sql.SQL(", ").join(sql.Placeholder() for _ in cols),
        )
        if table == "claims":
            query = query + sql.SQL(" RETURNING id")
        with self._conn() as conn:
            cur = conn.execute(query, [row[c] for c in cols])
            return cur.fetchone()[0] if table == "claims" else 0

    def select(self, table: str, where: dict[str, Any] | None = None, limit: int = 50) -> list[dict[str, Any]]:
        if table not in ALLOWED_COLUMNS:
            raise ValueError("unknown table")
        where = where or {}
        if any(k not in ALLOWED_COLUMNS[table] | {"status", "id"} for k in where):
            raise ValueError(f"cannot filter {table} on those columns")
        sql = self.sql
        query = sql.SQL("SELECT * FROM {}").format(sql.Identifier(table))
        if where:
            conditions = [sql.SQL("{} = {}").format(sql.Identifier(k), sql.Placeholder()) for k in where]
            query = query + sql.SQL(" WHERE ") + sql.SQL(" AND ").join(conditions)
        query = query + sql.SQL(" ORDER BY {} DESC LIMIT {}").format(sql.Identifier(ORDER_BY[table]), sql.Placeholder())
        with self._conn() as conn:
            cur = conn.execute(query, [*where.values(), limit])
            names = [d.name for d in cur.description]
            return [dict(zip(names, row)) for row in cur.fetchall()]

    def update_claim(self, claim_id: int, status: str, reviewer: str) -> bool:
        with self._conn() as conn:
            cur = conn.execute(
                "UPDATE claims SET status = %s, reviewer = %s, decided_at = now() "
                "WHERE id = %s AND status = 'pending_review'",
                [status, reviewer, claim_id],
            )
            return cur.rowcount == 1


def database(url: str) -> Any:
    return PostgresDB(url) if url else MemoryDB()
