from typing import Optional
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from app.repositories.base_repositories import BaseRepository
from app.models.blog import Blog, BlogStatus

class BlogRepository(BaseRepository[Blog]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(model=Blog, session=session)

    async def get_by_slug(self, slug: str) -> Optional[Blog]:
        stmt = select(Blog).where(Blog.slug == slug)
        result = await self.session.exec(stmt)
        return result.first()
        
    async def get_published_by_slug(self, slug: str) -> Optional[Blog]:
        stmt = select(Blog).where(Blog.slug == slug, Blog.status == BlogStatus.PUBLISHED)
        result = await self.session.exec(stmt)
        return result.first()
