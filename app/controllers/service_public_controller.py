from fastapi import APIRouter, Depends
from dependency_injector.wiring import inject, Provide

from app.core.config.container import Container
from app.services.service_service import ServiceService
from app.core.utils.response import ApiResponse

router = APIRouter(prefix="/public/services", tags=["Public - Services"])

@router.get("/featured")
@inject
async def get_featured_services(
    limit: int = 3,
    service_service: ServiceService = Depends(Provide[Container.service_service])
):
    services = await service_service.get_featured_services(limit)
    return ApiResponse(data=services)

@router.get("/{slug}")
@inject
async def get_service_by_slug(
    slug: str,
    service_service: ServiceService = Depends(Provide[Container.service_service])
):
    service = await service_service.get_public_service_by_slug(slug)
    return ApiResponse(data=service)

@router.get("/")
@inject
async def get_public_services(
    service_service: ServiceService = Depends(Provide[Container.service_service])
):
    services = await service_service.get_public_services()
    return ApiResponse(data=services)
