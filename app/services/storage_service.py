from typing import Optional, List, Dict, Any
from uuid import UUID
from fastapi import UploadFile

from app.core.utils.date_time_helper import DateTimeHelper
from app.core.exceptions.business_exceptions import MediaUploadException


class StorageService:
    """Service for file storage operations with database tracking"""
    
    def __init__(
        self,
        media_service: Optional[Any] = None
    ):
        self.media_service = media_service
    
    def _generate_object_name(
        self,
        user_id: UUID,
        folder: str,
        filename: str
    ) -> str:
        """Generate object name/path for storage"""
        now = DateTimeHelper.now_utc()
        timestamp = int(now.timestamp())
        date_path = f"{now.year}/{now.month:02d}"
        
        return f"{folder}/{user_id}/{date_path}/{timestamp}_{filename}"
    
    async def upload_media(
        self,
        file: UploadFile,
        user_id: UUID,
        folder: str = "media",
        metadata: Optional[dict] = None,
        is_used: Optional[bool] = None
    ) -> dict:
        """Upload media file to storage and save record to database"""
        if not file.filename:
            raise MediaUploadException(
                message="Filename is required",
                details={"field": "file"}
            )
        
        file_content = await file.read()
        
        object_name = self._generate_object_name(
            user_id=user_id,
            folder=folder,
            filename=file.filename
        )
        
        file_metadata = {
            "original_filename": file.filename,
            "uploaded_at": DateTimeHelper.now_utc().isoformat(),
            "user_id": str(user_id),
            **(metadata or {})
        }
        
        await self.storage_repository.upload_file(
            file_data=file_content,
            object_name=object_name,
            content_type=file.content_type or "application/octet-stream",
            metadata=file_metadata
        )
        
        media_path = self.storage_repository.get_media_path(object_name)
        
        media_record = None
        if self.media_service:
            media_record = await self.media_service.create_media_record(
                object_name=object_name,
                filename=file.filename,
                content_type=file.content_type or "application/octet-stream",
                size=len(file_content),
                url=media_path,
                user_id=user_id,
                folder=folder,
                is_used=is_used
            )
        
        return {
            "object_name": object_name,
            "filename": file.filename,
            "content_type": file.content_type,
            "size": len(file_content),
            "url": media_path,
            "media_id": str(media_record.id) if media_record else None
        }
    
    async def initiate_chunked_upload(
        self,
        filename: str,
        content_type: str,
        total_size: int,
        user_id: UUID,
        folder: str = "media",
        chunk_size: int = 5 * 1024 * 1024,
        metadata: Optional[dict] = None
    ) -> Dict[str, Any]:
        """Initiate chunked upload and generate presigned URLs for all chunks"""
        if not filename:
            raise MediaUploadException(
                message="Filename is required",
                details={"field": "filename"}
            )
        
        object_name = self._generate_object_name(
            user_id=user_id,
            folder=folder,
            filename=filename
        )
        
        file_metadata = {
            "original_filename": filename,
            "uploaded_at": DateTimeHelper.now_utc().isoformat(),
            "user_id": str(user_id),
            "total_size": str(total_size),
            **(metadata or {})
        }
        
        upload_id = self.storage_repository.initiate_multipart_upload(
            object_name=object_name,
            content_type=content_type,
            metadata=file_metadata
        )
        
        total_chunks = (total_size + chunk_size - 1) // chunk_size
        
        presigned_urls = []
        for part_number in range(1, total_chunks + 1):
            url = self.storage_repository.get_presigned_url_for_part(
                object_name=object_name,
                upload_id=upload_id,
                part_number=part_number,
                expires_seconds=3600
            )
            presigned_urls.append({
                "part_number": part_number,
                "url": url,
                "chunk_size": chunk_size if part_number < total_chunks else (total_size % chunk_size or chunk_size)
            })
        
        return {
            "upload_id": upload_id,
            "object_name": object_name,
            "filename": filename,
            "content_type": content_type,
            "total_size": total_size,
            "total_chunks": total_chunks,
            "chunk_size": chunk_size,
            "presigned_urls": presigned_urls,
            "user_id": str(user_id),
            "folder": folder
        }
    
    async def complete_chunked_upload(
        self,
        object_name: str,
        upload_id: str,
        parts: List[Dict[str, Any]],
        filename: str,
        content_type: str,
        size: int,
        user_id: UUID,
        folder: str = "media",
        is_used: Optional[bool] = None
    ) -> Dict[str, Any]:
        """Complete chunked upload and save record to database"""
        try:
            self.storage_repository.complete_multipart_upload(
                object_name=object_name,
                upload_id=upload_id,
                parts=parts
            )
            
            media_path = self.storage_repository.get_media_path(object_name)
            
            media_record = None
            if self.media_service:
                media_record = await self.media_service.create_media_record(
                    object_name=object_name,
                    filename=filename,
                    content_type=content_type,
                    size=size,
                    url=media_path,
                    user_id=user_id,
                    folder=folder,
                    is_used=is_used
                )
            
            return {
                "object_name": object_name,
                "upload_id": upload_id,
                "url": media_path,
                "status": "completed",
                "media_id": str(media_record.id) if media_record else None
            }
        except Exception as e:
            try:
                self.storage_repository.abort_multipart_upload(object_name, upload_id)
            except:
                pass
            
            raise MediaUploadException(
                message="Failed to complete chunked upload",
                details={"error": str(e)}
            )
    
    def get_media_path(self, object_name: str) -> str:
        """Get media path (bucket_name/object_name) - path only, no domain"""
        return self.storage_repository.get_media_path(object_name)
    
    async def download_media(self, object_name: str) -> bytes:
        """Download media file from storage"""
        return await self.storage_repository.download_file(object_name)
    
    async def delete_media(self, object_name: str) -> bool:
        """Delete media file from storage"""
        return await self.storage_repository.delete_file(object_name)
    
    async def abort_chunked_upload(self, object_name: str, upload_id: str) -> bool:
        """Abort chunked upload"""
        return self.storage_repository.abort_multipart_upload(object_name, upload_id)
