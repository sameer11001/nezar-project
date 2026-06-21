from typing import Optional, List
from datetime import datetime
from uuid import UUID
from pydantic import BaseModel
from app.models.blog import BlogStatus

class BlogCreate(BaseModel):
    title_ar: str
    title_en: Optional[str] = None
    excerpt_ar: Optional[str] = None
    excerpt_en: Optional[str] = None
    content_ar: str
    content_en: Optional[str] = None
    cover_image: Optional[str] = None
    tags: Optional[List[str]] = None
    status: BlogStatus = BlogStatus.DRAFT

class BlogUpdate(BaseModel):
    title_ar: Optional[str] = None
    title_en: Optional[str] = None
    excerpt_ar: Optional[str] = None
    excerpt_en: Optional[str] = None
    content_ar: Optional[str] = None
    content_en: Optional[str] = None
    cover_image: Optional[str] = None
    tags: Optional[List[str]] = None
    status: Optional[BlogStatus] = None

class BlogStatusUpdate(BaseModel):
    status: BlogStatus

class BlogSummary(BaseModel):
    id: UUID
    slug: str
    title_ar: str
    title_en: Optional[str] = None
    excerpt_ar: Optional[str] = None
    excerpt_en: Optional[str] = None
    cover_image: Optional[str] = None
    tags: Optional[List[str]] = None
    status: BlogStatus
    published_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

class BlogDetail(BlogSummary):
    content_ar: str
    content_en: Optional[str] = None
