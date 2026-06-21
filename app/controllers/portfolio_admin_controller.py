from fastapi import APIRouter, Depends, Query, status
from dependency_injector.wiring import inject, Provide
from typing import Optional
from uuid import UUID

from app.core.config.container import Container
from app.services.portfolio_service import PortfolioService
from app.core.security.admin_auth import require_admin
from app.models.schemas.portfolio_schema import PortfolioCreate, PortfolioUpdate, PortfolioStatusUpdate
from app.models.portfolio import PortfolioStatus
from app.core.utils.response import ApiResponse

router = APIRouter(prefix="/admin/portfolio", tags=["Admin - Portfolio"], dependencies=[Depends(require_admin)])

@router.get("/")
@inject
async def get_admin_portfolio(
    page: int = Query(1, ge=1),
    size: int = Query(12, ge=1, le=100),
    status_filter: Optional[PortfolioStatus] = None,
    portfolio_service: PortfolioService = Depends(Provide[Container.portfolio_service])
):
    page_data = await portfolio_service.get_admin_portfolio(page, size, status_filter)
    return ApiResponse(data=page_data)

@router.get("/{item_id}")
@inject
async def get_portfolio_by_id(
    item_id: UUID,
    portfolio_service: PortfolioService = Depends(Provide[Container.portfolio_service])
):
    item = await portfolio_service.get_portfolio_by_id(item_id)
    return ApiResponse(data=item)

@router.post("/", status_code=status.HTTP_201_CREATED)
@inject
async def create_portfolio(
    data: PortfolioCreate,
    portfolio_service: PortfolioService = Depends(Provide[Container.portfolio_service])
):
    item = await portfolio_service.create_portfolio(data)
    return ApiResponse(data=item)

@router.put("/{item_id}")
@inject
async def update_portfolio(
    item_id: UUID,
    data: PortfolioUpdate,
    portfolio_service: PortfolioService = Depends(Provide[Container.portfolio_service])
):
    item = await portfolio_service.update_portfolio(item_id, data)
    return ApiResponse(data=item)

@router.patch("/{item_id}/status")
@inject
async def update_portfolio_status(
    item_id: UUID,
    data: PortfolioStatusUpdate,
    portfolio_service: PortfolioService = Depends(Provide[Container.portfolio_service])
):
    item = await portfolio_service.update_portfolio_status(item_id, data)
    return ApiResponse(data=item)

@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
@inject
async def delete_portfolio(
    item_id: UUID,
    portfolio_service: PortfolioService = Depends(Provide[Container.portfolio_service])
):
    await portfolio_service.delete_portfolio(item_id)
    return None
