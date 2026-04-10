from __future__ import annotations

import logging

from fastapi import FastAPI

from app.api.routes import router

logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="Text-to-SQL (llama.cpp)",
    version="0.1.0",
    description="Natural language to PostgreSQL using an OpenAI-compatible llama.cpp server.",
)

app.include_router(router, prefix="/api")
