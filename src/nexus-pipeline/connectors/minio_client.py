from minio import Minio
from minio.error import S3Error
import os
from config.settings import settings
from config.logging_config import get_logger

logger = get_logger(__name__)

class MinioClient:
    def __init__(self):
        self.client = Minio(
            settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=settings.MINIO_SECURE
        )

    def ensure_bucket_exists(self, bucket_name: str):
        if not self.client.bucket_exists(bucket_name):
            self.client.make_bucket(bucket_name)
            logger.info(f"Bucket created: {bucket_name}")

    def list_objects(self, bucket: str, prefix: str = "", recursive: bool = True):
        try:
            return self.client.list_objects(bucket, prefix=prefix, recursive=recursive)
        except S3Error as e:
            logger.error(f"Error listing objects: {e}")
            return []

    def download_file(self, bucket: str, object_name: str, local_path: str):
        try:
            self.client.fget_object(bucket, object_name, local_path)
            logger.info(f"Downloaded {object_name} to {local_path}")
        except S3Error as e:
            logger.error(f"Error downloading file: {e}")
            raise

    def upload_file(self, bucket: str, local_path: str, object_name: str):
        try:
            self.client.fput_object(bucket, object_name, local_path)
            logger.info(f"Uploaded {local_path} to {bucket}/{object_name}")
        except S3Error as e:
            logger.error(f"Error uploading file: {e}")
            raise

    def file_exists(self, bucket: str, object_name: str) -> bool:
        try:
            self.client.stat_object(bucket, object_name)
            return True
        except S3Error:
            return False
