from __future__ import annotations

from typing import Any

from sqlalchemy import text
from sqlalchemy.engine import Engine, Result


def run_select(engine: Engine, sql: str, *, limit: int = 100) -> tuple[list[str], list[dict[str, Any]]]:
    wrapped = f"SELECT * FROM ({sql}) AS _q LIMIT :_lim"
    with engine.connect() as conn:
        result: Result[Any] = conn.execute(text(wrapped), {"_lim": limit})
        columns = list(result.keys())
        rows = result.mappings().all()
        return columns, [dict(r) for r in rows]
