import os
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator, Optional
from urllib.parse import parse_qs, urlparse

import psycopg
from dotenv import load_dotenv
from psycopg_pool import ConnectionPool

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

_pool: Optional[ConnectionPool] = None


def _is_pooled_url(url: str) -> bool:
    hostname = urlparse(url).hostname or ""
    return "-pooler" in hostname


def _build_url_kwargs(url: str) -> dict:
    kwargs: dict = {"connect_timeout": 10}
    parsed = urlparse(url)
    query = parse_qs(parsed.query)

    # Enforce SSL for cloud Postgres URLs when sslmode is not explicitly set.
    if "sslmode" not in query:
        kwargs["sslmode"] = "require"

    # Neon's -pooler runs PgBouncer in transaction pooling mode, which does not
    # preserve server-side prepared statements across transactions.
    if _is_pooled_url(url):
        kwargs["prepare_threshold"] = None

    return kwargs


def _get_local_conn_kwargs() -> dict:
    host = os.getenv("PGHOST")
    dbname = os.getenv("PGDATABASE")
    user = os.getenv("PGUSER")

    if not host or not dbname or not user:
        raise RuntimeError(
            "Database configuration is missing. Set DATABASE_URL or local PGHOST/PGDATABASE/PGUSER."
        )

    return {
        "host": host,
        "port": os.getenv("PGPORT", "5432"),
        "dbname": dbname,
        "user": user,
        "password": os.getenv("PGPASSWORD"),
    }


def _resolve_target(direct: bool = False) -> tuple[Optional[str], dict]:
    if direct:
        url = os.getenv("DATABASE_URL_UNPOOLED") or os.getenv("DATABASE_URL")
    else:
        url = os.getenv("DATABASE_URL")

    if url:
        return url, _build_url_kwargs(url)

    return None, _get_local_conn_kwargs()


def init_pool() -> None:
    global _pool
    if _pool is not None:
        return

    url, kwargs = _resolve_target(direct=False)
    conninfo = url or ""

    _pool = ConnectionPool(
        conninfo=conninfo,
        kwargs=kwargs,
        min_size=1,
        max_size=5,
        max_idle=240.0,
        timeout=15.0,
        check=ConnectionPool.check_connection,
        open=False,
    )
    _pool.open(wait=True)


def close_pool() -> None:
    global _pool
    if _pool is not None:
        _pool.close()
        _pool = None


@contextmanager
def get_connection() -> Iterator[psycopg.Connection]:
    if _pool is not None:
        with _pool.connection() as conn:
            yield conn
        return

    url, kwargs = _resolve_target(direct=False)
    if url:
        with psycopg.connect(url, **kwargs) as conn:
            yield conn
    else:
        with psycopg.connect(**kwargs) as conn:
            yield conn


@contextmanager
def get_direct_connection() -> Iterator[psycopg.Connection]:
    """Use direct (non-pooled) connection for schema migrations and DDL."""
    url, kwargs = _resolve_target(direct=True)
    if url:
        with psycopg.connect(url, **kwargs) as conn:
            yield conn
    else:
        with psycopg.connect(**kwargs) as conn:
            yield conn


def get_local_connection() -> psycopg.Connection:
    """Explicitly connect to local PostgreSQL using PG* environment variables."""
    return psycopg.connect(**_get_local_conn_kwargs())
