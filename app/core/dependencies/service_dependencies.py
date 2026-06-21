from app.services.media_service import MediaService
from app.services.storage_service import StorageService
from fastapi import Depends
from dependency_injector.wiring import Provide, inject
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.config.container import Container
from app.core.infrastructure.database_dependencies import get_db_session
from app.core.security.JwtUtility import get_current_user
from app.repositories.storage_repository import StorageRepository

@inject
def get_storage_service(
    session: AsyncSession = Depends(get_db_session),
    storage_repository: StorageRepository = Depends(Provide[Container.storage_repository]),
) -> StorageService:
    return StorageService(
        storage_repository=storage_repository,
        media_service=MediaService(session=session),
    )
