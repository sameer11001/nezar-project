from typing import Optional, List
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel
from app.models.portfolio import PortfolioStatus

class PortfolioCreate(BaseModel):
    title_ar: str
    title_en: Optional[str] = None
    cover_image: str
    images: Optional[List[str]] = None
    category: str
    is_featured: bool = False
    sort_order: int = 0
    status: PortfolioStatus = PortfolioStatus.ACTIVE

class PortfolioUpdate(BaseModel):
    title_ar: Optional[str] = None
    title_en: Optional[str] = None
    cover_image: Optional[str] = None
    images: Optional[List[str]] = None
    category: Optional[str] = None
    is_featured: Optional[bool] = None
    sort_order: Optional[int] = None
    status: Optional[PortfolioStatus] = None

class PortfolioStatusUpdate(BaseModel):
    status: PortfolioStatus

class PortfolioResponse(BaseModel):
    id: UUID
    slug: str
    title_ar: str
    title_en: Optional[str] = None
    cover_image: str
    images: Optional[List[str]] = None
    category: str
    is_featured: bool
    sort_order: int
    status: PortfolioStatus
    created_at: datetime
    updated_at: datetime
