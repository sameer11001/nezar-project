from typing import Optional
from uuid import UUID
from sqlmodel import or_
from app.models.blog import Blog, BlogStatus
from app.models.schemas.blog_schema import BlogCreate, BlogUpdate, BlogStatusUpdate
from app.repositories.blog_repository import BlogRepository
from app.core.exceptions.http_exceptions import NotFoundException, BadRequestException
from app.core.utils.slug import generate_slug
from app.core.utils.date_time_helper import DateTimeHelper
from app.core.utils.pagination import paginate

class BlogService:
    def __init__(self, blog_repository: BlogRepository) -> None:
        self.blog_repository = blog_repository

    async def _ensure_unique_slug(self, title: str) -> str:
        base_slug = generate_slug(title)
        slug = base_slug
        counter = 1
        while await self.blog_repository.get_by_slug(slug):
            slug = f"{base_slug}-{counter}"
            counter += 1
        return slug

    # --- Public Methods ---
    
    async def get_public_blogs(self, page: int, size: int, search: Optional[str] = None):
        query = self.blog_repository.session.query(Blog).where(Blog.status == BlogStatus.PUBLISHED)
        
        if search:
            query = query.where(
                or_(
                    Blog.title_ar.ilike(f"%{search}%"),
                    Blog.title_en.ilike(f"%{search}%"),
                    Blog.excerpt_ar.ilike(f"%{search}%"),
                    Blog.excerpt_en.ilike(f"%{search}%")
                )
            )
            
        query = query.order_by(Blog.published_at.desc())
        return await paginate(self.blog_repository.session, query, page, size)

    async def get_featured_blogs(self, limit: int = 3):
        # Can use published_at desc as featured for now, or add an is_featured flag
        query = self.blog_repository.session.query(Blog)\
            .where(Blog.status == BlogStatus.PUBLISHED)\
            .order_by(Blog.published_at.desc())\
            .limit(limit)
        result = await self.blog_repository.session.exec(query)
        return list(result.all())

    async def get_public_blog_by_slug(self, slug: str) -> Blog:
        blog = await self.blog_repository.get_published_by_slug(slug)
        if not blog:
            raise NotFoundException(f"Published blog with slug {slug} not found")
        return blog

    # --- Admin Methods ---

    async def get_admin_blogs(self, page: int, size: int, status: Optional[BlogStatus] = None):
        query = self.blog_repository.session.query(Blog)
        if status:
            query = query.where(Blog.status == status)
        query = query.order_by(Blog.created_at.desc())
        return await paginate(self.blog_repository.session, query, page, size)

    async def get_blog_by_id(self, blog_id: UUID) -> Blog:
        return await self.blog_repository.get_by_id(blog_id)

    async def create_blog(self, data: BlogCreate) -> Blog:
        slug = await self._ensure_unique_slug(data.title_ar)
        
        blog = Blog(
            slug=slug,
            **data.model_dump()
        )
        
        if blog.status == BlogStatus.PUBLISHED:
            blog.published_at = DateTimeHelper.now_utc()
            
        return await self.blog_repository.create(blog)

    async def update_blog(self, blog_id: UUID, data: BlogUpdate) -> Blog:
        blog = await self.blog_repository.get_by_id(blog_id)
        
        update_data = data.model_dump(exclude_unset=True)
        
        if "title_ar" in update_data and update_data["title_ar"] != blog.title_ar:
            update_data["slug"] = await self._ensure_unique_slug(update_data["title_ar"])
            
        if "status" in update_data:
            if update_data["status"] == BlogStatus.PUBLISHED and blog.status != BlogStatus.PUBLISHED:
                if not blog.published_at:
                    update_data["published_at"] = DateTimeHelper.now_utc()
        
        return await self.blog_repository.update(blog_id, update_data)

    async def update_blog_status(self, blog_id: UUID, data: BlogStatusUpdate) -> Blog:
        return await self.update_blog(blog_id, BlogUpdate(status=data.status))

    async def delete_blog(self, blog_id: UUID) -> None:
        await self.blog_repository.delete(blog_id)
