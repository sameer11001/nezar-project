from typing import Optional
from uuid import UUID
from app.models.testimonial import Testimonial, TestimonialStatus
from app.models.schemas.testimonial_schema import TestimonialCreate, TestimonialUpdate, TestimonialStatusUpdate
from app.repositories.testimonial_repository import TestimonialRepository
from app.core.utils.pagination import paginate

class TestimonialService:
    def __init__(self, testimonial_repository: TestimonialRepository) -> None:
        self.testimonial_repository = testimonial_repository

    # --- Public Methods ---
    
    async def get_public_testimonials(self, page: int, size: int):
        query = self.testimonial_repository.session.query(Testimonial)\
            .where(Testimonial.status == TestimonialStatus.ACTIVE)\
            .order_by(Testimonial.created_at.desc())
        return await paginate(self.testimonial_repository.session, query, page, size)

    async def get_featured_testimonials(self, limit: int = 5):
        query = self.testimonial_repository.session.query(Testimonial)\
            .where(Testimonial.status == TestimonialStatus.ACTIVE, Testimonial.is_featured == True)\
            .order_by(Testimonial.created_at.desc())\
            .limit(limit)
        result = await self.testimonial_repository.session.exec(query)
        return list(result.all())

    # --- Admin Methods ---

    async def get_admin_testimonials(self, page: int, size: int, status: Optional[TestimonialStatus] = None):
        query = self.testimonial_repository.session.query(Testimonial)
        if status:
            query = query.where(Testimonial.status == status)
        query = query.order_by(Testimonial.created_at.desc())
        return await paginate(self.testimonial_repository.session, query, page, size)

    async def get_testimonial_by_id(self, item_id: UUID) -> Testimonial:
        return await self.testimonial_repository.get_by_id(item_id)

    async def create_testimonial(self, data: TestimonialCreate) -> Testimonial:
        item = Testimonial(**data.model_dump())
        return await self.testimonial_repository.create(item)

    async def update_testimonial(self, item_id: UUID, data: TestimonialUpdate) -> Testimonial:
        update_data = data.model_dump(exclude_unset=True)
        return await self.testimonial_repository.update(item_id, update_data)

    async def update_testimonial_status(self, item_id: UUID, data: TestimonialStatusUpdate) -> Testimonial:
        return await self.update_testimonial(item_id, TestimonialUpdate(status=data.status))

    async def delete_testimonial(self, item_id: UUID) -> None:
        await self.testimonial_repository.delete(item_id)
