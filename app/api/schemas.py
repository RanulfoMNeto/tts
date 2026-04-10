from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class TextToSqlRequest(BaseModel):
    question: str = Field(..., min_length=1, description="Natural language question")


class TextToSqlResponse(BaseModel):
    sql: str
    schema_preview: str = Field(
        default="",
        description="Pseudo-DDL sent to the model (may be truncated in the response).",
    )


class ExecuteSqlRequest(BaseModel):
    sql: str = Field(..., min_length=1)


class ExecuteSqlResponse(BaseModel):
    columns: list[str]
    rows: list[dict[str, Any]]
