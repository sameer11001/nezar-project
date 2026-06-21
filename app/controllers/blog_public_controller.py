from fastapi import APIRouter, Depends, Query
from dependency_injector.wiring import inject, Provide
from typing import Optional

from app.core.config.container import Container
from app.services.blog_service import BlogService
from app.core.utils.response import ApiResponse

router = APIRouter(prefix="/public/blogs", tags=["Public - Blogs"])

@router.get("/featured")
@inject
async def get_featured_blogs(
    limit: int = 3,
    blog_service: BlogService = Depends(Provide[Container.blog_service])
):
    blogs = await blog_service.get_featured_blogs(limit)
    return ApiResponse(data=blogs)

@router.get("/{slug}")
@inject
async def get_blog_by_slug(
    slug: str,
    blog_service: BlogService = Depends(Provide[Container.blog_service])
):
    blog = await blog_service.get_public_blog_by_slug(slug)
    return ApiResponse(data=blog)

@router.get("/")
@inject
async def get_public_blogs(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    search: Optional[str] = None,
    blog_service: BlogService = Depends(Provide[Container.blog_service])
):
    page_data = await blog_service.get_public_blogs(page, size, search)
    return ApiResponse(data=page_data)
