from typing import Optional
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel
from app.models.service import ServiceStatus

class ServiceCreate(BaseModel):
    name_ar: str
    name_en: Optional[str] = None
    description_ar: str
    description_en: Optional[str] = None
    icon: Optional[str] = None
    cover_image: Optional[str] = None
    is_featured: bool = False
    sort_order: int = 0
    status: ServiceStatus = ServiceStatus.ACTIVE

class ServiceUpdate(BaseModel):
    name_ar: Optional[str] = None
    name_en: Optional[str] = None
    description_ar: Optional[str] = None
    description_en: Optional[str] = None
    icon: Optional[str] = None
    cover_image: Optional[str] = None
    is_featured: Optional[bool] = None
    sort_order: Optional[int] = None
    status: Optional[ServiceStatus] = None

class ServiceStatusUpdate(BaseModel):
    status: ServiceStatus

class ServiceResponse(BaseModel):
    id: UUID
    slug: str
    name_ar: str
    name_en: Optional[str] = None
    description_ar: str
    description_en: Optional[str] = None
    icon: Optional[str] = None
    cover_image: Optional[str] = None
    is_featured: bool
    sort_order: int
    status: ServiceStatus
    created_at: datetime
    updated_at: datetime
