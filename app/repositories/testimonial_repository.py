from sqlmodel.ext.asyncio.session import AsyncSession
from app.repositories.base_repositories import BaseRepository
from app.models.testimonial import Testimonial

class TestimonialRepository(BaseRepository[Testimonial]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(model=Testimonial, session=session)
