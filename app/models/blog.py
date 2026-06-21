from sqlmodel import Field, Column
from sqlalchemy import ARRAY, String
from typing import Optional, List
from datetime import datetime
from enum import Enum
from app.models.base_entity import BaseEntity

class BlogStatus(str, Enum):
    DRAFT = "DRAFT"
    PUBLISHED = "PUBLISHED"
    ARCHIVED = "ARCHIVED"

class Blog(BaseEntity, table=True):
    __tablename__ = "blogs"
    
    slug: str = Field(unique=True, index=True, max_length=255)
    title_ar: str = Field(max_length=500)
    title_en: Optional[str] = None
    excerpt_ar: Optional[str] = None
    excerpt_en: Optional[str] = None
    content_ar: str
    content_en: Optional[str] = None
    cover_image: Optional[str] = None
    tags: Optional[List[str]] = Field(default=None, sa_column=Column(ARRAY(String)))
    status: BlogStatus = Field(default=BlogStatus.DRAFT)
    published_at: Optional[datetime] = None
