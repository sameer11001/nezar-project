from __future__ import annotations

import logging
from typing import AsyncGenerator

from dependency_injector.wiring import Provide, inject
from fastapi import Depends
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.config.container import Container
from app.core.infrastructure.database import PostgresDatabase

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Core session helper
# ---------------------------------------------------------------------------

async def _setup_plain_session(
    db: PostgresDatabase,
) -> AsyncGenerator[AsyncSession, None]:
    """
    Open a plain session, yield, then commit or rollback.
    """
    async with db.create_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


# ---------------------------------------------------------------------------
# FastAPI dependency — used by all routes
# ---------------------------------------------------------------------------

@inject
async def get_db_session(
    db: PostgresDatabase = Depends(Provide[Container.psql]),
) -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency that provides an ``AsyncSession`` for any route.
    """
    async for session in _setup_plain_session(db):
        yield session

get_public_session = get_db_session
get_webhook_session = get_db_session
