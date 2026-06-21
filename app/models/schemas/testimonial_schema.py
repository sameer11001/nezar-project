from typing import Optional
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, Field
from app.models.testimonial import TestimonialStatus

class TestimonialCreate(BaseModel):
    author_name: str
    author_title: Optional[str] = None
    content_ar: str
    content_en: Optional[str] = None
    rating: int = Field(default=5, ge=1, le=5)
    is_featured: bool = False
    status: TestimonialStatus = TestimonialStatus.ACTIVE

class TestimonialUpdate(BaseModel):
    author_name: Optional[str] = None
    author_title: Optional[str] = None
    content_ar: Optional[str] = None
    content_en: Optional[str] = None
    rating: Optional[int] = Field(default=None, ge=1, le=5)
    is_featured: Optional[bool] = None
    status: Optional[TestimonialStatus] = None

class TestimonialStatusUpdate(BaseModel):
    status: TestimonialStatus

class TestimonialResponse(BaseModel):
    id: UUID
    author_name: str
    author_title: Optional[str] = None
    content_ar: str
    content_en: Optional[str] = None
    rating: int
    is_featured: bool
    status: TestimonialStatus
    created_at: datetime
    updated_at: datetime
