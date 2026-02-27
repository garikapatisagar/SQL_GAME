import logging
import threading
from contextlib import contextmanager
from typing import Generator, Optional

import psycopg2
from psycopg2.extensions import connection as _PGConnection
from psycopg2.pool import SimpleConnectionPool

from app.core.config import get_settings

logger = logging.getLogger(__name__)

settings = get_settings()
_pool: Optional[SimpleConnectionPool] = None
_pool_lock = threading.Lock()


def init_pool() -> SimpleConnectionPool:
    """Initialise the global psycopg2 connection pool."""
    global _pool
    if _pool is None:
        with _pool_lock:
            if _pool is None:
                logger.info("Creating PostgreSQL pool to %s:%s", settings.db_host, settings.db_port)
                _pool = SimpleConnectionPool(
                    settings.db_min_conn,
                    settings.db_max_conn,
                    dsn=settings.database_dsn,
                )
    return _pool


def close_pool() -> None:
    """Close the psycopg2 connection pool."""
    global _pool
    if _pool:
        with _pool_lock:
            if _pool:
                logger.info("Closing PostgreSQL pool")
                _pool.closeall()
                _pool = None


@contextmanager
def get_connection() -> Generator[_PGConnection, None, None]:
    """Yield a read-only connection from the pool."""
    pool = init_pool()
    conn = pool.getconn()
    try:
        conn.set_session(readonly=True, autocommit=True)
        with conn.cursor() as cur:
            cur.execute("SET statement_timeout = %s;", (settings.query_timeout_ms,))
        yield conn
    finally:
        pool.putconn(conn)
