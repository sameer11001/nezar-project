from fastapi import APIRouter, Depends, status
from dependency_injector.wiring import inject, Provide
from typing import Optional
from uuid import UUID

from app.core.config.container import Container
from app.services.service_service import ServiceService
from app.core.security.admin_auth import require_admin
from app.models.schemas.service_schema import ServiceCreate, ServiceUpdate, ServiceStatusUpdate
from app.models.service import ServiceStatus
from app.core.utils.response import ApiResponse

router = APIRouter(prefix="/admin/services", tags=["Admin - Services"], dependencies=[Depends(require_admin)])

@router.get("/")
@inject
async def get_admin_services(
    service_status: Optional[ServiceStatus] = None,
    service_service: ServiceService = Depends(Provide[Container.service_service])
):
    services = await service_service.get_admin_services(service_status)
    return ApiResponse(data=services)

@router.get("/{service_id}")
@inject
async def get_service_by_id(
    service_id: UUID,
    service_service: ServiceService = Depends(Provide[Container.service_service])
):
    service = await service_service.get_service_by_id(service_id)
    return ApiResponse(data=service)

@router.post("/", status_code=status.HTTP_201_CREATED)
@inject
async def create_service(
    data: ServiceCreate,
    service_service: ServiceService = Depends(Provide[Container.service_service])
):
    service = await service_service.create_service(data)
    return ApiResponse(data=service)

@router.put("/{service_id}")
@inject
async def update_service(
    service_id: UUID,
    data: ServiceUpdate,
    service_service: ServiceService = Depends(Provide[Container.service_service])
):
    service = await service_service.update_service(service_id, data)
    return ApiResponse(data=service)

@router.patch("/{service_id}/status")
@inject
async def update_service_status(
    service_id: UUID,
    data: ServiceStatusUpdate,
    service_service: ServiceService = Depends(Provide[Container.service_service])
):
    service = await service_service.update_service_status(service_id, data)
    return ApiResponse(data=service)

@router.delete("/{service_id}", status_code=status.HTTP_204_NO_CONTENT)
@inject
async def delete_service(
    service_id: UUID,
    service_service: ServiceService = Depends(Provide[Container.service_service])
):
    await service_service.delete_service(service_id)
    return None
