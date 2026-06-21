from typing import Optional, List
from uuid import UUID
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.media import Media
from app.repositories.base_repositories import OffsetPage
from app.repositories.media_repository import MediaRepository
from app.core.exceptions.http_exceptions import NotFoundException


class MediaService:
    """Service for media operations"""
    
    def __init__(
        self,
        session: Optional[AsyncSession] = None,
        media_repository: Optional[MediaRepository] = None,
    ):
        if session is None and media_repository is None:
            raise ValueError("session or media_repository is required")

        self.media_repository = media_repository or MediaRepository(session)

    async def get_by_id(self, media_id: UUID) -> Optional[Media]:
        return await self.media_repository.get_optional_by_id(media_id)
    
    async def create_media_record(
        self,
        object_name: str,
        filename: str,
        content_type: str,
        size: int,
        url: str,
        user_id: UUID,
        folder: str = "media",
        is_used: Optional[bool] = None
    ) -> Media:
        """Create media record in database"""
        media = Media(
            object_name=object_name,
            filename=filename,
            content_type=content_type,
            size=size,
            url=url,
            folder=folder,
            user_id=user_id,
            is_used=is_used
        )
        return await self.media_repository.create(media)
    
    async def get_by_object_name(self, object_name: str) -> Optional[Media]:
        """Get media by object name"""
        return await self.media_repository.get_by_object_name(object_name)
    
    async def get_by_user(
        self,
        user_id: UUID,
        skip: int = 0,
        limit: int = 100
    ) -> List[Media]:
        """Get all media for a user"""
        return await self.media_repository.get_by_user(user_id, skip, limit)

    async def get_user_page(
        self,
        user_id: UUID,
        skip: int = 0,
        limit: int = 100,
    ) -> OffsetPage[Media]:
        return await self.media_repository.get_user_page(user_id, skip, limit)
    
    async def mark_as_used(self, media_id: UUID, is_used: bool = True) -> Media:
        """Mark media as used/unused"""
        media = await self.media_repository.get_optional_by_id(media_id)
        if not media:
            raise NotFoundException(
                message="Media not found",
                details={"media_id": str(media_id)}
            )
        return await self.media_repository.mark_as_used(media, is_used)
    
    async def validate_business_rules(self, obj: Media) -> bool:
        """Validate business rules for media"""
        return True
