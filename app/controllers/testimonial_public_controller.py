from fastapi import APIRouter, Depends, Query
from dependency_injector.wiring import inject, Provide

from app.core.config.container import Container
from app.services.testimonial_service import TestimonialService
from app.core.utils.response import ApiResponse

router = APIRouter(prefix="/public/testimonials", tags=["Public - Testimonials"])

@router.get("/featured")
@inject
async def get_featured_testimonials(
    limit: int = 5,
    testimonial_service: TestimonialService = Depends(Provide[Container.testimonial_service])
):
    items = await testimonial_service.get_featured_testimonials(limit)
    return ApiResponse(data=items)

@router.get("/")
@inject
async def get_public_testimonials(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    testimonial_service: TestimonialService = Depends(Provide[Container.testimonial_service])
):
    page_data = await testimonial_service.get_public_testimonials(page, size)
    return ApiResponse(data=page_data)
