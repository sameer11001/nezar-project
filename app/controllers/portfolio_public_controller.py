from fastapi import APIRouter, Depends, Query
from dependency_injector.wiring import inject, Provide
from typing import Optional

from app.core.config.container import Container
from app.services.portfolio_service import PortfolioService
from app.core.utils.response import ApiResponse

router = APIRouter(prefix="/public/portfolio", tags=["Public - Portfolio"])

@router.get("/featured")
@inject
async def get_featured_portfolio(
    limit: int = 4,
    portfolio_service: PortfolioService = Depends(Provide[Container.portfolio_service])
):
    items = await portfolio_service.get_featured_portfolio(limit)
    return ApiResponse(data=items)

@router.get("/categories")
@inject
async def get_portfolio_categories(
    portfolio_service: PortfolioService = Depends(Provide[Container.portfolio_service])
):
    categories = await portfolio_service.get_categories()
    return ApiResponse(data=categories)

@router.get("/{slug}")
@inject
async def get_portfolio_by_slug(
    slug: str,
    portfolio_service: PortfolioService = Depends(Provide[Container.portfolio_service])
):
    item = await portfolio_service.get_public_portfolio_by_slug(slug)
    return ApiResponse(data=item)

@router.get("/")
@inject
async def get_public_portfolio(
    page: int = Query(1, ge=1),
    size: int = Query(12, ge=1, le=100),
    category: Optional[str] = None,
    portfolio_service: PortfolioService = Depends(Provide[Container.portfolio_service])
):
    page_data = await portfolio_service.get_public_portfolio(page, size, category)
    return ApiResponse(data=page_data)
