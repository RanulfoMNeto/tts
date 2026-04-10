from __future__ import annotations

from functools import lru_cache

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine


@lru_cache
def get_engine(database_url: str) -> Engine:
    """Return a cached SQLAlchemy engine for the given database URL."""
    return create_engine(database_url, pool_pre_ping=True)
