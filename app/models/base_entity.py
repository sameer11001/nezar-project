from datetime import datetime
from uuid import UUID
from typing import Optional
from app.core.utils.date_time_helper import DateTimeHelper
from sqlmodel import Field, SQLModel
from uuid6 import uuid7
from sqlalchemy import DateTime
from abc import ABC

def uuid7_std() -> UUID:
    return UUID(bytes=uuid7().bytes)

class Base(ABC, SQLModel, table=False):
    pass

class TimeStamps(SQLModel, table=False):
    created_at: datetime = Field(
        default_factory=DateTimeHelper.now_utc,
        nullable=False,
        index=True,
        sa_type=DateTime(timezone=True),
    )

    updated_at: datetime = Field(
        default_factory=DateTimeHelper.now_utc,
        nullable=False,
        sa_type=DateTime(timezone=True),
        sa_column_kwargs={"onupdate": DateTimeHelper.now_utc},
    )

    
class UUIDModel(SQLModel, table=False):
    id: UUID = Field(
        default_factory=uuid7_std,
        primary_key=True,
        index=True,
        nullable=False,
    )

class BaseEntity(Base, TimeStamps, UUIDModel, table=False):
    pass