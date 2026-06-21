from typing import Optional
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from app.repositories.base_repositories import BaseRepository
from app.models.service import Service, ServiceStatus

class ServiceRepository(BaseRepository[Service]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(model=Service, session=session)

    async def get_by_slug(self, slug: str) -> Optional[Service]:
        stmt = select(Service).where(Service.slug == slug)
        result = await self.session.exec(stmt)
        return result.first()
        
    async def get_active_by_slug(self, slug: str) -> Optional[Service]:
        stmt = select(Service).where(Service.slug == slug, Service.status == ServiceStatus.ACTIVE)
        result = await self.session.exec(stmt)
        return result.first()
