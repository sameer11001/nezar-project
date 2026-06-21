from fastapi import APIRouter, Depends, Query, status
from dependency_injector.wiring import inject, Provide
from typing import Optional
from uuid import UUID

from app.core.config.container import Container
from app.services.testimonial_service import TestimonialService
from app.core.security.admin_auth import require_admin
from app.models.schemas.testimonial_schema import TestimonialCreate, TestimonialUpdate, TestimonialStatusUpdate
from app.models.testimonial import TestimonialStatus
from app.core.utils.response import ApiResponse

router = APIRouter(prefix="/admin/testimonials", tags=["Admin - Testimonials"], dependencies=[Depends(require_admin)])

@router.get("/")
@inject
async def get_admin_testimonials(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    status_filter: Optional[TestimonialStatus] = None,
    testimonial_service: TestimonialService = Depends(Provide[Container.testimonial_service])
):
    page_data = await testimonial_service.get_admin_testimonials(page, size, status_filter)
    return ApiResponse(data=page_data)

@router.get("/{item_id}")
@inject
async def get_testimonial_by_id(
    item_id: UUID,
    testimonial_service: TestimonialService = Depends(Provide[Container.testimonial_service])
):
    item = await testimonial_service.get_testimonial_by_id(item_id)
    return ApiResponse(data=item)

@router.post("/", status_code=status.HTTP_201_CREATED)
@inject
async def create_testimonial(
    data: TestimonialCreate,
    testimonial_service: TestimonialService = Depends(Provide[Container.testimonial_service])
):
    item = await testimonial_service.create_testimonial(data)
    return ApiResponse(data=item)

@router.put("/{item_id}")
@inject
async def update_testimonial(
    item_id: UUID,
    data: TestimonialUpdate,
    testimonial_service: TestimonialService = Depends(Provide[Container.testimonial_service])
):
    item = await testimonial_service.update_testimonial(item_id, data)
    return ApiResponse(data=item)

@router.patch("/{item_id}/status")
@inject
async def update_testimonial_status(
    item_id: UUID,
    data: TestimonialStatusUpdate,
    testimonial_service: TestimonialService = Depends(Provide[Container.testimonial_service])
):
    item = await testimonial_service.update_testimonial_status(item_id, data)
    return ApiResponse(data=item)

@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
@inject
async def delete_testimonial(
    item_id: UUID,
    testimonial_service: TestimonialService = Depends(Provide[Container.testimonial_service])
):
    await testimonial_service.delete_testimonial(item_id)
    return None
