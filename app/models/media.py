from uuid import UUID
from typing import Optional, TYPE_CHECKING
from sqlmodel import Field, Relationship
from sqlalchemy import Index
from app.models.base_entity import BaseEntity

if TYPE_CHECKING:
    from app.models.user import User


class Media(BaseEntity, table=True):
    __tablename__ = "media"
    
    # Storage information
    object_name: str = Field(nullable=False, index=True)
    filename: str = Field(nullable=False)
    content_type: str = Field(nullable=False)
    size: int = Field(nullable=False)
    url: str = Field(nullable=False)
    
    # Metadata
    folder: str = Field(default="media", nullable=False)
    
    # Usage tracking
    is_used: Optional[bool] = Field(default=None, nullable=True)
    
    # Relationships
    user_id: UUID = Field(foreign_key="users.id", index=True, nullable=False)
    
    user: "User" = Relationship(back_populates="media_items")

    __table_args__ = (
        Index("idx_media_user_created", "user_id", "created_at"),
    )
