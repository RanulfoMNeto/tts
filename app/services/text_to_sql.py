from __future__ import annotations

from app.config import Settings
from app.services.llm_client import chat_completion
from app.services.sql_guard import assert_read_only_sql, extract_sql_from_llm_output

SYSTEM_PROMPT = """You translate questions (any common language) into exactly one PostgreSQL query.
Rules:
- Use only tables and columns present in the provided schema.
- Reply with SQL only, preferably inside a ```sql ... ``` fenced block.
- Avoid unnecessary comments.
- Prefer explicit SELECT lists; aggregate when appropriate.
- If the question is ambiguous, choose the most likely business interpretation."""

USER_TEMPLATE = """Schema:
{schema}

Question:
{question}

Output the single SQL statement."""


async def generate_sql(
    settings: Settings,
    *,
    question: str,
    schema_ddl: str,
) -> str:
    schema_block = schema_ddl.strip() or "(no user tables found in the catalog)"
    user = USER_TEMPLATE.format(schema=schema_block, question=question.strip())
    raw = await chat_completion(settings, system=SYSTEM_PROMPT, user=user)
    sql = extract_sql_from_llm_output(raw)
    return assert_read_only_sql(sql)
