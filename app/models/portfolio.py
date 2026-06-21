from sqlmodel import Field, Column
from sqlalchemy import ARRAY, String
from typing import Optional, List
from enum import Enum
from app.models.base_entity import BaseEntity

class PortfolioStatus(str, Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"

class Portfolio(BaseEntity, table=True):
    __tablename__ = "portfolio"
    
    slug: str = Field(unique=True, index=True, max_length=255)
    title_ar: str = Field(max_length=500)
    title_en: Optional[str] = None
    cover_image: str
    images: Optional[List[str]] = Field(default=None, sa_column=Column(ARRAY(String)))
    category: str
    is_featured: bool = Field(default=False)
    sort_order: int = Field(default=0)
    status: PortfolioStatus = Field(default=PortfolioStatus.ACTIVE)
