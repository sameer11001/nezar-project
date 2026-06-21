from sqlmodel import Field
from typing import Optional
from enum import Enum
from app.models.base_entity import BaseEntity

class ServiceStatus(str, Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"

class Service(BaseEntity, table=True):
    __tablename__ = "services"
    
    slug: str = Field(unique=True, index=True, max_length=255)
    name_ar: str = Field(max_length=500)
    name_en: Optional[str] = None
    description_ar: str
    description_en: Optional[str] = None
    icon: Optional[str] = None
    cover_image: Optional[str] = None
    is_featured: bool = Field(default=False)
    sort_order: int = Field(default=0)
    status: ServiceStatus = Field(default=ServiceStatus.ACTIVE)
