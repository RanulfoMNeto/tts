from __future__ import annotations

import re


def extract_sql_from_llm_output(raw: str) -> str:
    raw = raw.strip()
    fence = re.search(r"```(?:sql)?\s*([\s\S]*?)```", raw, re.IGNORECASE)
    if fence:
        return fence.group(1).strip()
    return raw


def _single_statement(sql: str) -> str:
    sql = sql.strip().rstrip(";")
    if not sql:
        raise ValueError("Empty SQL.")
    parts = [p.strip() for p in sql.split(";") if p.strip()]
    if len(parts) != 1:
        raise ValueError("Only one SQL statement is allowed.")
    return parts[0]


def assert_read_only_sql(sql: str) -> str:
    sql = _single_statement(sql)
    first = sql.lstrip().split(None, 1)[0].upper()
    if first not in ("SELECT", "WITH"):
        raise ValueError("Only SELECT or WITH queries are allowed.")
    return sql
