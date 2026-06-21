from typing import List, Optional
from uuid import UUID

from sqlalchemy.exc import SQLAlchemyError
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.exceptions.business_exceptions import DatabaseException
from app.models.media import Media
from app.repositories.base_repositories import BaseRepository, OffsetPage


class MediaRepository(BaseRepository[Media]):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        super().__init__(Media, session)

    async def get_by_object_name(self, object_name: str) -> Optional[Media]:
        try:
            statement = select(Media).where(Media.object_name == object_name)
            result = await self.session.exec(statement)
            return result.first()
        except SQLAlchemyError as e:
            raise DatabaseException(
                message="Failed to retrieve media by object name",
                details={"object_name": object_name, "error": str(e)},
            )

    async def get_by_user(
        self,
        user_id: UUID,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Media]:
        try:
            statement = (
                select(Media)
                .where(Media.user_id == user_id)
                .offset(skip)
                .limit(limit)
            )
            result = await self.session.exec(statement)
            return list(result.all())
        except SQLAlchemyError as e:
            raise DatabaseException(
                message="Failed to retrieve user media",
                details={"user_id": str(user_id), "error": str(e)},
            )

    async def get_user_page(
        self,
        user_id: UUID,
        skip: int = 0,
        limit: int = 100,
    ) -> OffsetPage[Media]:
        return await self.get_page(
            offset=skip,
            limit=limit,
            filters=[Media.user_id == user_id],
        )

    async def mark_as_used(self, media: Media, is_used: bool = True) -> Media:
        try:
            media.is_used = is_used
            self.session.add(media)
            await self.session.commit()
            await self.session.refresh(media)
            return media
        except SQLAlchemyError as e:
            await self.session.rollback()
            raise DatabaseException(
                message="Failed to update media usage status",
                details={"media_id": str(media.id), "error": str(e)},
            )
