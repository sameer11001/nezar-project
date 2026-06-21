from fastapi import APIRouter, Depends, Query, status
from dependency_injector.wiring import inject, Provide
from typing import Optional
from uuid import UUID

from app.core.config.container import Container
from app.services.blog_service import BlogService
from app.core.security.admin_auth import require_admin
from app.models.schemas.blog_schema import BlogCreate, BlogUpdate, BlogStatusUpdate
from app.models.blog import BlogStatus
from app.core.utils.response import ApiResponse

router = APIRouter(prefix="/admin/blogs", tags=["Admin - Blogs"], dependencies=[Depends(require_admin)])

@router.get("/")
@inject
async def get_admin_blogs(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    blog_status: Optional[BlogStatus] = None,
    blog_service: BlogService = Depends(Provide[Container.blog_service])
):
    page_data = await blog_service.get_admin_blogs(page, size, blog_status)
    return ApiResponse(data=page_data)

@router.get("/{blog_id}")
@inject
async def get_blog_by_id(
    blog_id: UUID,
    blog_service: BlogService = Depends(Provide[Container.blog_service])
):
    blog = await blog_service.get_blog_by_id(blog_id)
    return ApiResponse(data=blog)

@router.post("/", status_code=status.HTTP_201_CREATED)
@inject
async def create_blog(
    data: BlogCreate,
    blog_service: BlogService = Depends(Provide[Container.blog_service])
):
    blog = await blog_service.create_blog(data)
    return ApiResponse(data=blog)

@router.put("/{blog_id}")
@inject
async def update_blog(
    blog_id: UUID,
    data: BlogUpdate,
    blog_service: BlogService = Depends(Provide[Container.blog_service])
):
    blog = await blog_service.update_blog(blog_id, data)
    return ApiResponse(data=blog)

@router.patch("/{blog_id}/status")
@inject
async def update_blog_status(
    blog_id: UUID,
    data: BlogStatusUpdate,
    blog_service: BlogService = Depends(Provide[Container.blog_service])
):
    blog = await blog_service.update_blog_status(blog_id, data)
    return ApiResponse(data=blog)

@router.delete("/{blog_id}", status_code=status.HTTP_204_NO_CONTENT)
@inject
async def delete_blog(
    blog_id: UUID,
    blog_service: BlogService = Depends(Provide[Container.blog_service])
):
    await blog_service.delete_blog(blog_id)
    return None
