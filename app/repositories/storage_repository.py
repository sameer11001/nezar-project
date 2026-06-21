from typing import Any, Dict, List, Optional

from app.core.infrastructure.storage import StorageClient


class StorageRepository:
    """Repository wrapper for object-storage operations."""

    def __init__(self, storage_client: StorageClient) -> None:
        self.storage_client = storage_client

    async def upload_file(
        self,
        *,
        file_data: bytes,
        object_name: str,
        content_type: str,
        metadata: Optional[dict] = None,
    ) -> str:
        async with self.storage_client:
            return await self.storage_client.upload_file(
                file_data=file_data,
                object_name=object_name,
                content_type=content_type,
                metadata=metadata,
            )

    def get_media_path(self, object_name: str) -> str:
        
        return self.storage_client.get_media_path(object_name)

    def get_public_url(self, object_name: str) -> str:
        return self.storage_client.get_public_url(object_name)

    def get_presigned_url(
        self,
        object_name: str,
        expires_seconds: int = 3600,
    ) -> str:
        return self.storage_client.get_presigned_url(
            object_name=object_name,
            expires_seconds=expires_seconds,
        )

    async def download_file(self, object_name: str) -> bytes:
        async with self.storage_client:
            return await self.storage_client.download_file(object_name)

    async def delete_file(self, object_name: str) -> bool:
        async with self.storage_client:
            return await self.storage_client.delete_file(object_name)

    async def file_exists(self, object_name: str) -> bool:
        async with self.storage_client:
            return await self.storage_client.file_exists(object_name)

    def initiate_multipart_upload(
        self,
        *,
        object_name: str,
        content_type: str,
        metadata: Optional[dict] = None,
    ) -> str:
        return self.storage_client.initiate_multipart_upload(
            object_name=object_name,
            content_type=content_type,
            metadata=metadata,
        )

    def get_presigned_url_for_part(
        self,
        *,
        object_name: str,
        upload_id: str,
        part_number: int,
        expires_seconds: int = 3600,
    ) -> str:
        return self.storage_client.get_presigned_url_for_part(
            object_name=object_name,
            upload_id=upload_id,
            part_number=part_number,
            expires_seconds=expires_seconds,
        )

    def complete_multipart_upload(
        self,
        *,
        object_name: str,
        upload_id: str,
        parts: List[Dict[str, Any]],
    ) -> str:
        return self.storage_client.complete_multipart_upload(
            object_name=object_name,
            upload_id=upload_id,
            parts=parts,
        )

    def abort_multipart_upload(
        self,
        object_name: str,
        upload_id: str,
    ) -> bool:
        return self.storage_client.abort_multipart_upload(
            object_name=object_name,
            upload_id=upload_id,
        )

    def list_multipart_uploads(
        self,
        prefix: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        return self.storage_client.list_multipart_uploads(prefix=prefix)
