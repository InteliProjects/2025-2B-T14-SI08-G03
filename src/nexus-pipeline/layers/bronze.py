import os
import pytesseract
from minio import Minio
from pdf2image import convert_from_path
from connectors.minio_client import MinioClient
from config.settings import settings
from config.logging_config import get_logger

logger = get_logger(__name__)

class BronzeLayer:
    def __init__(self):
        self.minio = MinioClient()
        self.temp_pdf_dir = "temp_processing/01_pdfs"
        self.temp_txt_dir = "temp_processing/02_ocr_txt"
        
        os.makedirs(self.temp_pdf_dir, exist_ok=True)
        os.makedirs(self.temp_txt_dir, exist_ok=True)
        
        self.minio.ensure_bucket_exists(settings.BUCKET_BRONZE)

    def download_from_minio(self):
        logger.info(f"Connecting to Source MinIO at {settings.SOURCE_MINIO_ENDPOINT}")
        
        # Configure Source Client
        source_client = Minio(
            settings.SOURCE_MINIO_ENDPOINT,
            access_key=settings.SOURCE_MINIO_ACCESS_KEY,
            secret_key=settings.SOURCE_MINIO_SECRET_KEY,
            secure=False
        )
        
        source_bucket = settings.SOURCE_MINIO_BUCKET
        prefix = settings.SOURCE_MINIO_PREFIX
        
        try:
            objects = source_client.list_objects(source_bucket, prefix=prefix, recursive=True)
        except Exception as e:
            logger.error(f"Error accessing source MinIO: {e}")
            return {"error": str(e)}

        downloaded_count = 0
        skipped_count = 0
        
        for obj in objects:
            if not obj.object_name.endswith('.pdf'):
                continue
            
            # Filter by DOCUMENT_SCHEMAS keys and determine folder
            matched_schema = None
            # Normalize object path to find the category folder
            # Example: "SKZ Oberle - Amostra DOCS/CNPJ/file.pdf"
            path_parts = obj.object_name.split('/')
            
            for schema_key in settings.DOCUMENT_SCHEMAS.keys():
                # Check if schema key matches any part of the path (case-insensitive)
                normalized_key = schema_key.replace('_', ' ').lower()
                
                for part in path_parts:
                    if normalized_key == part.replace('_', ' ').lower():
                        matched_schema = schema_key
                        break
                if matched_schema:
                    break
            
            if not matched_schema:
                continue
                
            # Check if already processed in bronze (internal MinIO)
            filename = os.path.basename(obj.object_name)
            # Preserve structure: SCHEMA_KEY/filename.txt
            bronze_object_name = f"{matched_schema}/{filename.replace('.pdf', '.txt')}"
            
            if self.minio.file_exists(settings.BUCKET_BRONZE, bronze_object_name):
                skipped_count += 1
                continue
            
            # Local path with structure
            local_folder = os.path.join(self.temp_pdf_dir, matched_schema)
            os.makedirs(local_folder, exist_ok=True)
            local_path = os.path.join(local_folder, filename)
            
            try:
                logger.info(f"Downloading {obj.object_name} to {local_path}...")
                source_client.fget_object(source_bucket, obj.object_name, local_path)
                
                # Validate PDF header
                if os.path.exists(local_path):
                    with open(local_path, 'rb') as f:
                        header = f.read(4)
                        if header != b'%PDF':
                            logger.warning(f"File {local_path} does not appear to be a valid PDF (header: {header}). Deleting.")
                            os.remove(local_path)
                            continue
                
                downloaded_count += 1
            except Exception as e:
                logger.error(f"Error downloading {obj.object_name}: {e}")
            
        return {"downloaded": downloaded_count, "skipped": skipped_count}

    def process_ocr(self):
        processed_count = 0
        failed_count = 0
        
        # Walk through subdirectories to process files by category
        for root, dirs, files in os.walk(self.temp_pdf_dir):
            for pdf_file in files:
                if not pdf_file.endswith('.pdf'):
                    continue
                
                pdf_path = os.path.join(root, pdf_file)
                
                # Determine category from folder name
                # root is like "temp_processing/01_pdfs/CNPJ"
                category = os.path.basename(root)
                
                txt_filename = pdf_file.replace('.pdf', '.txt')
                
                # Create output directory structure
                output_folder = os.path.join(self.temp_txt_dir, category)
                os.makedirs(output_folder, exist_ok=True)
                
                txt_path = os.path.join(output_folder, txt_filename)
                
                try:
                    logger.info(f"Processing OCR for {category}/{pdf_file}")
                    images = convert_from_path(pdf_path, dpi=settings.OCR_DPI)
                    full_text = ""
                    
                    for img in images:
                        text = pytesseract.image_to_string(img, lang=settings.OCR_LANG)
                        full_text += text + "\n"
                    
                    with open(txt_path, 'w', encoding='utf-8') as f:
                        f.write(full_text)
                    
                    # Upload to Bronze with structure: CATEGORY/filename.txt
                    minio_object_name = f"{category}/{txt_filename}"
                    self.minio.upload_file(settings.BUCKET_BRONZE, txt_path, minio_object_name)
                    processed_count += 1
                    
                    # Cleanup
                    os.remove(pdf_path)
                    os.remove(txt_path)
                    
                except Exception as e:
                    logger.error(f"Failed to process {pdf_file}: {e}")
                    failed_count += 1
                
        return {"processed": processed_count, "failed": failed_count}

# Airflow Callables
def run_bronze_download(**context):
    layer = BronzeLayer()
    metrics = layer.download_from_minio()
    logger.info(f"Bronze Download Metrics: {metrics}")
    return metrics

def run_bronze_ocr(**context):
    layer = BronzeLayer()
    metrics = layer.process_ocr()
    logger.info(f"Bronze OCR Metrics: {metrics}")
    return metrics
