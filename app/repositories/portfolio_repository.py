from typing import Optional, List
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from app.repositories.base_repositories import BaseRepository
from app.models.portfolio import Portfolio, PortfolioStatus

class PortfolioRepository(BaseRepository[Portfolio]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(model=Portfolio, session=session)

    async def get_by_slug(self, slug: str) -> Optional[Portfolio]:
        stmt = select(Portfolio).where(Portfolio.slug == slug)
        result = await self.session.exec(stmt)
        return result.first()
        
    async def get_active_by_slug(self, slug: str) -> Optional[Portfolio]:
        stmt = select(Portfolio).where(Portfolio.slug == slug, Portfolio.status == PortfolioStatus.ACTIVE)
        result = await self.session.exec(stmt)
        return result.first()
        
    async def get_categories(self) -> List[str]:
        stmt = select(Portfolio.category).where(Portfolio.status == PortfolioStatus.ACTIVE).distinct()
        result = await self.session.exec(stmt)
        return list(result.all())
