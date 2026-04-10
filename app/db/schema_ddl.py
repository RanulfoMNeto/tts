from __future__ import annotations

import textwrap

from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine

_SYSTEM_SCHEMAS = frozenset({"information_schema", "pg_catalog", "pg_toast"})


def _ddl_for_table(engine: Engine, schema: str, table: str) -> str:
    q = text(
        """
        SELECT column_name, data_type, is_nullable
        FROM information_schema.columns
        WHERE table_schema = :schema AND table_name = :table
        ORDER BY ordinal_position
        """
    )
    with engine.connect() as conn:
        rows = conn.execute(q, {"schema": schema, "table": table}).fetchall()
    if not rows:
        return ""
    col_lines = []
    for column_name, data_type, is_nullable in rows:
        null_sql = " NULL" if (is_nullable or "").upper() == "YES" else " NOT NULL"
        col_lines.append(f'    "{column_name}" {data_type}{null_sql}')
    cols = ",\n".join(col_lines)
    full_name = f'"{schema}"."{table}"' if schema != "public" else f'"{table}"'
    return f"CREATE TABLE {full_name} (\n{cols}\n);"


def build_postgres_schema_ddl(engine: Engine) -> str:
    """Build pseudo-DDL from the PostgreSQL catalog for LLM context."""
    insp = inspect(engine)
    parts: list[str] = []
    for schema in insp.get_schema_names():
        if schema in _SYSTEM_SCHEMAS:
            continue
        for table in insp.get_table_names(schema=schema):
            ddl = _ddl_for_table(engine, schema, table)
            if ddl:
                parts.append(ddl)
    if not parts:
        return ""
    header = textwrap.dedent(
        """
        -- Current PostgreSQL schema. Generate valid SQL only for these tables.
        -- Quote identifiers with double quotes when required.
        """
    ).strip()
    return header + "\n\n" + "\n\n".join(parts)
