from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.schemas import ExecuteSqlRequest, ExecuteSqlResponse, TextToSqlRequest, TextToSqlResponse
from app.config import Settings, get_settings
from app.db.schema_ddl import build_postgres_schema_ddl
from app.deps import EngineDep
from app.services.query_runner import run_select
from app.services.sql_guard import assert_read_only_sql
from app.services.text_to_sql import generate_sql

router = APIRouter(tags=["text-to-sql"])

_SCHEMA_PREVIEW_MAX = 4000


@router.post("/text-to-sql", response_model=TextToSqlResponse)
async def text_to_sql(
    body: TextToSqlRequest,
    settings: Annotated[Settings, Depends(get_settings)],
    engine: EngineDep,
) -> TextToSqlResponse:
    schema_ddl = build_postgres_schema_ddl(engine)
    try:
        sql = await generate_sql(settings, question=body.question, schema_ddl=schema_ddl)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Failed to generate SQL: {e}",
        ) from e
    preview = schema_ddl
    if len(preview) > _SCHEMA_PREVIEW_MAX:
        preview = preview[:_SCHEMA_PREVIEW_MAX] + "\n[truncated]"
    return TextToSqlResponse(sql=sql, schema_preview=preview)


@router.post("/execute-sql", response_model=ExecuteSqlResponse)
def execute_sql(
    body: ExecuteSqlRequest,
    settings: Annotated[Settings, Depends(get_settings)],
    engine: EngineDep,
) -> ExecuteSqlResponse:
    if not settings.allow_sql_execute:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="SQL execution is disabled (ALLOW_SQL_EXECUTE=false).",
        )
    try:
        sql = assert_read_only_sql(body.sql)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)) from e
    try:
        columns, rows = run_select(engine, sql)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"SQL execution error: {e}",
        ) from e
    return ExecuteSqlResponse(columns=columns, rows=rows)


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
