import boto3
from botocore.exceptions import ClientError
from typing import Optional
import os
import uuid
from app.config import settings
from pathlib import Path


class S3Service:
    def __init__(self):
        # Check if S3 is configured
        if settings.AWS_ACCESS_KEY_ID and settings.S3_BUCKET_NAME:
            self.s3_client = boto3.client(
                's3',
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                region_name=settings.AWS_REGION
            )
            self.bucket_name = settings.S3_BUCKET_NAME
            self.use_s3 = True
        else:
            self.use_s3 = False
            # Create local storage directory
            Path(settings.LOCAL_STORAGE_PATH).mkdir(parents=True, exist_ok=True)
    
    async def upload_file(
        self, 
        file_content: bytes, 
        filename: str, 
        content_type: str
    ) -> str:
        """Upload file to S3 or local storage"""
        # Generate unique filename
        file_extension = Path(filename).suffix
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        
        if self.use_s3:
            return await self._upload_to_s3(file_content, unique_filename, content_type)
        else:
            return await self._upload_to_local(file_content, unique_filename)
    
    async def _upload_to_s3(
        self, 
        file_content: bytes, 
        filename: str, 
        content_type: str
    ) -> str:
        """Upload file to AWS S3"""
        try:
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=filename,
                Body=file_content,
                ContentType=content_type,
                ACL='public-read'  # Make file publicly accessible
            )
            
            # Return S3 URL
            url = f"https://{self.bucket_name}.s3.{settings.AWS_REGION}.amazonaws.com/{filename}"
            return url
        
        except ClientError as e:
            raise Exception(f"Failed to upload to S3: {str(e)}")
    
    async def _upload_to_local(self, file_content: bytes, filename: str) -> str:
        """Upload file to local storage (fallback)"""
        file_path = os.path.join(settings.LOCAL_STORAGE_PATH, filename)
        
        with open(file_path, "wb") as f:
            f.write(file_content)
        
        # Return local URL (you may need to adjust this based on your setup)
        return f"/uploads/{filename}"
    
    async def delete_file(self, file_url: str) -> bool:
        """Delete file from S3 or local storage"""
        if self.use_s3:
            # Extract filename from S3 URL
            filename = file_url.split('/')[-1]
            try:
                self.s3_client.delete_object(
                    Bucket=self.bucket_name,
                    Key=filename
                )
                return True
            except ClientError:
                return False
        else:
            # Delete from local storage
            filename = file_url.split('/')[-1]
            file_path = os.path.join(settings.LOCAL_STORAGE_PATH, filename)
            
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
            return False


# Singleton instance
s3_service = S3Service()
