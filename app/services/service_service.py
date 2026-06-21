from typing import Optional
from uuid import UUID
from app.models.service import Service, ServiceStatus
from app.models.schemas.service_schema import ServiceCreate, ServiceUpdate, ServiceStatusUpdate
from app.repositories.service_repository import ServiceRepository
from app.core.exceptions.http_exceptions import NotFoundException
from app.core.utils.slug import generate_slug

class ServiceService:
    def __init__(self, service_repository: ServiceRepository) -> None:
        self.service_repository = service_repository

    async def _ensure_unique_slug(self, name: str) -> str:
        base_slug = generate_slug(name)
        slug = base_slug
        counter = 1
        while await self.service_repository.get_by_slug(slug):
            slug = f"{base_slug}-{counter}"
            counter += 1
        return slug

    # --- Public Methods ---
    
    async def get_public_services(self):
        query = self.service_repository.session.query(Service)\
            .where(Service.status == ServiceStatus.ACTIVE)\
            .order_by(Service.sort_order.asc(), Service.created_at.desc())
        result = await self.service_repository.session.exec(query)
        return list(result.all())

    async def get_featured_services(self, limit: int = 3):
        query = self.service_repository.session.query(Service)\
            .where(Service.status == ServiceStatus.ACTIVE, Service.is_featured == True)\
            .order_by(Service.sort_order.asc())\
            .limit(limit)
        result = await self.service_repository.session.exec(query)
        return list(result.all())

    async def get_public_service_by_slug(self, slug: str) -> Service:
        service = await self.service_repository.get_active_by_slug(slug)
        if not service:
            raise NotFoundException(f"Active service with slug {slug} not found")
        return service

    # --- Admin Methods ---

    async def get_admin_services(self, status: Optional[ServiceStatus] = None):
        query = self.service_repository.session.query(Service)
        if status:
            query = query.where(Service.status == status)
        query = query.order_by(Service.sort_order.asc())
        result = await self.service_repository.session.exec(query)
        return list(result.all())

    async def get_service_by_id(self, service_id: UUID) -> Service:
        return await self.service_repository.get_by_id(service_id)

    async def create_service(self, data: ServiceCreate) -> Service:
        slug = await self._ensure_unique_slug(data.name_ar)
        service = Service(slug=slug, **data.model_dump())
        return await self.service_repository.create(service)

    async def update_service(self, service_id: UUID, data: ServiceUpdate) -> Service:
        service = await self.service_repository.get_by_id(service_id)
        update_data = data.model_dump(exclude_unset=True)
        
        if "name_ar" in update_data and update_data["name_ar"] != service.name_ar:
            update_data["slug"] = await self._ensure_unique_slug(update_data["name_ar"])
            
        return await self.service_repository.update(service_id, update_data)

    async def update_service_status(self, service_id: UUID, data: ServiceStatusUpdate) -> Service:
        return await self.update_service(service_id, ServiceUpdate(status=data.status))

    async def delete_service(self, service_id: UUID) -> None:
        await self.service_repository.delete(service_id)
