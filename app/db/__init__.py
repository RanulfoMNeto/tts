"""Database engine and catalog introspection for prompt context."""

from app.db.engine import get_engine
from app.db.schema_ddl import build_postgres_schema_ddl

__all__ = ["build_postgres_schema_ddl", "get_engine"]
