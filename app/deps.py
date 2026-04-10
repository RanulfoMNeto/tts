from __future__ import annotations

from typing import Annotated

from fastapi import Depends
from sqlalchemy.engine import Engine

from app.config import Settings, get_settings
from app.db.engine import get_engine


def provide_engine(settings: Annotated[Settings, Depends(get_settings)]) -> Engine:
    return get_engine(settings.database_url)


EngineDep = Annotated[Engine, Depends(provide_engine)]
