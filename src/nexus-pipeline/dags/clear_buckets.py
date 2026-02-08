from connectors.minio_client import MinioClient
from config.settings import settings
from config.logging_config import get_logger

logger = get_logger(__name__)

def clear_bucket(bucket_name):
    client = MinioClient()
    if not client.client.bucket_exists(bucket_name):
        logger.info(f"Bucket {bucket_name} does not exist.")
        return

    objects = client.list_objects(bucket_name)
    count = 0
    for obj in objects:
        client.client.remove_object(bucket_name, obj.object_name)
        count += 1
    logger.info(f"Cleared {count} objects from {bucket_name}")

if __name__ == "__main__":
    logger.info("Clearing Bronze, Silver and Gold buckets...")
    clear_bucket(settings.BUCKET_BRONZE)
    clear_bucket(settings.BUCKET_SILVER)
    clear_bucket(settings.BUCKET_GOLD)
    logger.info("Done.")
