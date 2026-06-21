from typing import Optional
from uuid import UUID
from app.models.portfolio import Portfolio, PortfolioStatus
from app.models.schemas.portfolio_schema import PortfolioCreate, PortfolioUpdate, PortfolioStatusUpdate
from app.repositories.portfolio_repository import PortfolioRepository
from app.core.exceptions.http_exceptions import NotFoundException
from app.core.utils.slug import generate_slug
from app.core.utils.pagination import paginate

class PortfolioService:
    def __init__(self, portfolio_repository: PortfolioRepository) -> None:
        self.portfolio_repository = portfolio_repository

    async def _ensure_unique_slug(self, title: str) -> str:
        base_slug = generate_slug(title)
        slug = base_slug
        counter = 1
        while await self.portfolio_repository.get_by_slug(slug):
            slug = f"{base_slug}-{counter}"
            counter += 1
        return slug

    # --- Public Methods ---
    
    async def get_public_portfolio(self, page: int, size: int, category: Optional[str] = None):
        query = self.portfolio_repository.session.query(Portfolio)\
            .where(Portfolio.status == PortfolioStatus.ACTIVE)
            
        if category:
            query = query.where(Portfolio.category == category)
            
        query = query.order_by(Portfolio.sort_order.asc(), Portfolio.created_at.desc())
        return await paginate(self.portfolio_repository.session, query, page, size)

    async def get_featured_portfolio(self, limit: int = 4):
        query = self.portfolio_repository.session.query(Portfolio)\
            .where(Portfolio.status == PortfolioStatus.ACTIVE, Portfolio.is_featured == True)\
            .order_by(Portfolio.sort_order.asc())\
            .limit(limit)
        result = await self.portfolio_repository.session.exec(query)
        return list(result.all())

    async def get_categories(self):
        return await self.portfolio_repository.get_categories()

    async def get_public_portfolio_by_slug(self, slug: str) -> Portfolio:
        item = await self.portfolio_repository.get_active_by_slug(slug)
        if not item:
            raise NotFoundException(f"Active portfolio with slug {slug} not found")
        return item

    # --- Admin Methods ---

    async def get_admin_portfolio(self, page: int, size: int, status: Optional[PortfolioStatus] = None):
        query = self.portfolio_repository.session.query(Portfolio)
        if status:
            query = query.where(Portfolio.status == status)
        query = query.order_by(Portfolio.sort_order.asc(), Portfolio.created_at.desc())
        return await paginate(self.portfolio_repository.session, query, page, size)

    async def get_portfolio_by_id(self, item_id: UUID) -> Portfolio:
        return await self.portfolio_repository.get_by_id(item_id)

    async def create_portfolio(self, data: PortfolioCreate) -> Portfolio:
        slug = await self._ensure_unique_slug(data.title_ar)
        item = Portfolio(slug=slug, **data.model_dump())
        return await self.portfolio_repository.create(item)

    async def update_portfolio(self, item_id: UUID, data: PortfolioUpdate) -> Portfolio:
        item = await self.portfolio_repository.get_by_id(item_id)
        update_data = data.model_dump(exclude_unset=True)
        
        if "title_ar" in update_data and update_data["title_ar"] != item.title_ar:
            update_data["slug"] = await self._ensure_unique_slug(update_data["title_ar"])
            
        return await self.portfolio_repository.update(item_id, update_data)

    async def update_portfolio_status(self, item_id: UUID, data: PortfolioStatusUpdate) -> Portfolio:
        return await self.update_portfolio(item_id, PortfolioUpdate(status=data.status))

    async def delete_portfolio(self, item_id: UUID) -> None:
        await self.portfolio_repository.delete(item_id)
