from contextlib import asynccontextmanager
from typing import AsyncGenerator
import inspect
from pathlib import Path
from fastapi import FastAPI
from sqlmodel import SQLModel
from sqlalchemy.ext.asyncio import AsyncEngine

from app.core.config.container import Container
from app.core.infrastructure.database import PostgresDatabase

import logging

logger = logging.getLogger(__name__)
_REPO_ROOT = Path(__file__).resolve().parents[3]
_ALEMBIC_INI_PATH = _REPO_ROOT / "alembic.ini"


async def _maybe_await(result) -> None:
    if inspect.isawaitable(result):
        await result


async def create_database_tables(async_engine: AsyncEngine) -> None:

    try:
        logger.info("Creating database tables...")
        
        async with async_engine.begin() as conn:
            await conn.run_sync(SQLModel.metadata.create_all)
            
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Error creating database tables: {e}")
        raise

async def startup_tasks(app: FastAPI) -> None:

    try:
        logger.info("Starting application startup tasks...")
        
        container: Container = app.state.container
        await _maybe_await(container.init_resources())
        
        postgres_db: PostgresDatabase = container.psql()
        
        await create_database_tables(postgres_db._engine)
        

        logger.info("Application startup tasks completed successfully")
        
    except Exception as e:
        logger.error(f"Error during startup tasks: {e}")
        raise


async def shutdown_tasks(app: FastAPI) -> None:

    try:
        logger.info("Starting application shutdown tasks...")

        container: Container = app.state.container
        await _maybe_await(container.shutdown_resources())

        logger.info("Application shutdown tasks completed successfully")
        
    except Exception as e:
        logger.error(f"Error during shutdown tasks: {e}")
        raise


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:

    await startup_tasks(app)
    
    yield
    
    await shutdown_tasks(app)
