from typing import Optional, List, Dict, Any
from minio import Minio
from minio.error import S3Error
from io import BytesIO
from datetime import timedelta
import json
import logging

from app.core.exceptions.business_exceptions import MediaUploadException
from app.core.exceptions.http_exceptions import NotFoundException

logger = logging.getLogger(__name__)


class StorageClient:
    """MinIO/S3 storage client wrapper with public access support"""
    
    def __init__(
        self,
        endpoint: str,
        access_key: str,
        secret_key: str,
        use_ssl: bool = False,
        region: Optional[str] = None,
        bucket_name: str = "csync-media",
        make_public: bool = True
    ):
        self.bucket_name = bucket_name
        self.endpoint = endpoint
        self.use_ssl = use_ssl
        self.client = Minio(
            endpoint=endpoint,
            access_key=access_key,
            secret_key=secret_key,
            secure=use_ssl,
            region=region
        )
        self._ensure_bucket_exists()
        
        if make_public:
            self._set_bucket_public_policy()
    
    def _ensure_bucket_exists(self) -> None:
        """Create bucket if it doesn't exist"""
        try:
            if not self.client.bucket_exists(self.bucket_name):
                self.client.make_bucket(self.bucket_name)
        except S3Error as e:
            raise MediaUploadException(
                message="Failed to initialize storage bucket",
                details={"error": str(e)}
            )
    
    def _set_bucket_public_policy(self) -> None:
        """Set bucket policy to allow public read access"""
        try:
            policy = {
                "Version": "2012-10-17",
                "Statement": [
                    {
                        "Effect": "Allow",
                        "Principal": {"AWS": "*"},
                        "Action": ["s3:GetObject"],
                        "Resource": [f"arn:aws:s3:::{self.bucket_name}/*"]
                    }
                ]
            }
            
            self.client.set_bucket_policy(
                bucket_name=self.bucket_name,
                policy=json.dumps(policy)
            )
        except S3Error as e:
            logger.warning(f"Could not set bucket policy: {e}")
    
    async def upload_file(
        self,
        file_data: bytes,
        object_name: str,
        content_type: str,
        metadata: Optional[dict] = None
    ) -> str:
        """Upload file to storage"""
        try:
            file_stream = BytesIO(file_data)
            file_size = len(file_data)
            
            self.client.put_object(
                bucket_name=self.bucket_name,
                object_name=object_name,
                data=file_stream,
                length=file_size,
                content_type=content_type,
                metadata=metadata or {}
            )
            
            return object_name
        except S3Error as e:
            raise MediaUploadException(
                message="Failed to upload file",
                details={"object_name": object_name, "error": str(e)}
            )
    
    def get_media_path(self, object_name: str) -> str:
        """Get media path without domain (bucket_name/object_name)"""
        return f"{self.bucket_name}/{object_name}"
    
    def get_public_url(self, object_name: str) -> str:
        """Generate full public URL with domain"""
        protocol = "https" if self.use_ssl else "http"
        return f"{protocol}://{self.endpoint}/{self.bucket_name}/{object_name}"
    
    def get_presigned_url(
        self,
        object_name: str,
        expires_seconds: int = 3600
    ) -> str:
        """Generate presigned URL for temporary access"""
        try:
            url = self.client.presigned_get_object(
                bucket_name=self.bucket_name,
                object_name=object_name,
                expires=timedelta(seconds=expires_seconds)
            )
            return url
        except S3Error as e:
            raise MediaUploadException(
                message="Failed to generate presigned URL",
                details={"object_name": object_name, "error": str(e)}
            )
    
    async def download_file(self, object_name: str) -> bytes:
        """Download file from storage"""
        try:
            response = self.client.get_object(
                bucket_name=self.bucket_name,
                object_name=object_name
            )
            return response.read()
        except S3Error as e:
            if "NoSuchKey" in str(e) or "does not exist" in str(e):
                raise NotFoundException(
                    message="File not found",
                    details={"object_name": object_name}
                )
            raise MediaUploadException(
                message="Failed to download file",
                details={"object_name": object_name, "error": str(e)}
            )
    
    async def delete_file(self, object_name: str) -> bool:
        """Delete file from storage"""
        try:
            self.client.remove_object(
                bucket_name=self.bucket_name,
                object_name=object_name
            )
            return True
        except S3Error as e:
            raise MediaUploadException(
                message="Failed to delete file",
                details={"object_name": object_name, "error": str(e)}
            )
    
    async def file_exists(self, object_name: str) -> bool:
        """Check if file exists in storage"""
        try:
            self.client.stat_object(
                bucket_name=self.bucket_name,
                object_name=object_name
            )
            return True
        except S3Error:
            return False
    
    def initiate_multipart_upload(
        self,
        object_name: str,
        content_type: str,
        metadata: Optional[dict] = None
    ) -> str:
        """Initiate multipart upload"""
        try:
            upload_id = self.client._create_multipart_upload(
                bucket_name=self.bucket_name,
                object_name=object_name,
                metadata=metadata or {},
                sse=None
            )
            return upload_id
        except S3Error as e:
            raise MediaUploadException(
                message="Failed to initiate multipart upload",
                details={"object_name": object_name, "error": str(e)}
            )
    
    def get_presigned_url_for_part(
        self,
        object_name: str,
        upload_id: str,
        part_number: int,
        expires_seconds: int = 3600
    ) -> str:
        """Generate presigned URL for uploading a specific part"""
        try:
            from urllib.parse import urlencode
            
            query_params = {
                'uploadId': upload_id,
                'partNumber': str(part_number)
            }
            
            url = self.client.presigned_put_object(
                bucket_name=self.bucket_name,
                object_name=object_name,
                expires=timedelta(seconds=expires_seconds)
            )
            
            separator = '&' if '?' in url else '?'
            url_with_params = f"{url}{separator}{urlencode(query_params)}"
            
            return url_with_params
        except S3Error as e:
            raise MediaUploadException(
                message="Failed to generate presigned URL for part",
                details={
                    "object_name": object_name,
                    "upload_id": upload_id,
                    "part_number": part_number,
                    "error": str(e)
                }
            )
    
    def complete_multipart_upload(
        self,
        object_name: str,
        upload_id: str,
        parts: List[Dict[str, Any]]
    ) -> str:
        """Complete multipart upload by combining all parts"""
        try:
            parts_list = []
            for part in parts:
                parts_list.append({
                    'PartNumber': part['part_number'],
                    'ETag': part['etag']
                })
            
            self.client._complete_multipart_upload(
                bucket_name=self.bucket_name,
                object_name=object_name,
                upload_id=upload_id,
                parts=parts_list
            )
            
            return object_name
        except S3Error as e:
            raise MediaUploadException(
                message="Failed to complete multipart upload",
                details={
                    "object_name": object_name,
                    "upload_id": upload_id,
                    "error": str(e)
                }
            )
    
    def abort_multipart_upload(
        self,
        object_name: str,
        upload_id: str
    ) -> bool:
        """Abort/cancel multipart upload"""
        try:
            self.client._abort_multipart_upload(
                bucket_name=self.bucket_name,
                object_name=object_name,
                upload_id=upload_id
            )
            return True
        except S3Error as e:
            raise MediaUploadException(
                message="Failed to abort multipart upload",
                details={
                    "object_name": object_name,
                    "upload_id": upload_id,
                    "error": str(e)
                }
            )
    
    def list_multipart_uploads(
        self,
        prefix: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """List incomplete multipart uploads"""
        try:
            uploads = self.client.list_multipart_uploads(
                bucket_name=self.bucket_name,
                prefix=prefix
            )
            
            return [
                {
                    "object_name": upload.object_name,
                    "upload_id": upload.upload_id,
                    "initiated": upload.initiated.isoformat() if upload.initiated else None
                }
                for upload in uploads
            ]
        except S3Error as e:
            raise MediaUploadException(
                message="Failed to list multipart uploads",
                details={"error": str(e)}
            )
