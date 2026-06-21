from sqlmodel import Field
from typing import Optional
from enum import Enum
from app.models.base_entity import BaseEntity

class TestimonialStatus(str, Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"

class Testimonial(BaseEntity, table=True):
    __tablename__ = "testimonials"
    
    author_name: str = Field(max_length=255)
    author_title: Optional[str] = Field(default=None, max_length=255)
    content_ar: str
    content_en: Optional[str] = None
    rating: int = Field(default=5, ge=1, le=5)
    is_featured: bool = Field(default=False)
    status: TestimonialStatus = Field(default=TestimonialStatus.ACTIVE)
