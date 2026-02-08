import os
import json
import time
from typing import Dict, Any, List
from connectors.minio_client import MinioClient
from connectors.llm_client import LLMClient
from config.settings import settings
from config.logging_config import get_logger
from utils.helpers import clean_llm_json, validate_extracted_data

logger = get_logger(__name__)

class SilverLayer:
    def __init__(self):
        self.minio = MinioClient()
        self.llm = LLMClient()
        self.temp_json_dir = "temp_processing/03_structured_json"
        os.makedirs(self.temp_json_dir, exist_ok=True)
        
        self.minio.ensure_bucket_exists(settings.BUCKET_SILVER)

    def _create_extraction_prompt(self, text: str, doc_type: str, fields: List[str]) -> str:
        return f"""
        Extract the following fields from the document text below.
        Document Type: {doc_type}
        Fields to Extract: {', '.join(fields)}
        
        Return ONLY a valid JSON object with these fields. If a field is not found, use null.
        
        Document Text:
        {text[:4000]}  # Truncate to avoid token limits if necessary
        """

    def extract_with_llm(self):
        extracted_count = 0
        
        # List txt files in Bronze (recursive)
        objects = self.minio.list_objects(settings.BUCKET_BRONZE, recursive=True)
        
        for obj in objects:
            if not obj.object_name.endswith('.txt'):
                continue
            
            # Check if already in Silver
            json_name = obj.object_name.replace('.txt', '.json')
            if self.minio.file_exists(settings.BUCKET_SILVER, json_name):
                continue

            # Add delay to avoid Rate Limit (429)
            time.sleep(15) 
            
            # Determine doc type from folder structure: "CATEGORY/filename.txt"
            parts = obj.object_name.split('/')
            if len(parts) < 2:
                logger.warning(f"Skipping file with unexpected structure: {obj.object_name}")
                continue
                
            doc_type = parts[0]
            
            # Download TXT
            # Handle local path safely
            local_filename = os.path.basename(obj.object_name)
            local_txt_path = f"temp_{local_filename}"
            
            try:
                self.minio.download_file(settings.BUCKET_BRONZE, obj.object_name, local_txt_path)
                
                with open(local_txt_path, 'r', encoding='utf-8') as f:
                    text = f.read()
                
                schema = settings.DOCUMENT_SCHEMAS.get(doc_type, {})
                if not schema:
                    logger.warning(f"No schema found for type {doc_type}, skipping {obj.object_name}")
                    continue
                    
                fields = schema.get("fields", [])
                prompt = self._create_extraction_prompt(text, doc_type, fields)
                
                response = self.llm.generate(prompt)
                data = clean_llm_json(response)
                data['doc_type'] = doc_type
                data['source_file'] = obj.object_name
                
                # Save locally
                # Ensure directory exists for local json path if it has subfolders
                local_json_path = os.path.join(self.temp_json_dir, json_name)
                os.makedirs(os.path.dirname(local_json_path), exist_ok=True)
                
                with open(local_json_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                
                # Upload to Silver
                self.minio.upload_file(settings.BUCKET_SILVER, local_json_path, json_name)
                extracted_count += 1
                
            except Exception as e:
                logger.error(f"Error extracting {obj.object_name}: {e}")
            finally:
                if os.path.exists(local_txt_path):
                    os.remove(local_txt_path)
                    
        return {"extracted": extracted_count}

    def analyze_nulls(self, results=None):
        # In a real flow, we might read back from Silver to analyze
        # For this example, we can scan the temp dir or Silver bucket
        pass # Placeholder for logic

    def recover_nulls(self):
        # Logic to re-prompt LLM for specific missing fields
        recovered_count = 0
        
        objects = self.minio.list_objects(settings.BUCKET_SILVER)
        for obj in objects:
            local_path = f"temp_recover_{obj.object_name}"
            self.minio.download_file(settings.BUCKET_SILVER, obj.object_name, local_path)
            
            with open(local_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            null_fields = [k for k, v in data.items() if v is None]
            if null_fields:
                # Logic to recover...
                # For now, just log
                logger.info(f"Found null fields in {obj.object_name}: {null_fields}")
                
            os.remove(local_path)
            
        return {"recovered": recovered_count}

# Airflow Callables
def run_silver_extraction(**context):
    layer = SilverLayer()
    return layer.extract_with_llm()

def run_silver_null_recovery(**context):
    layer = SilverLayer()
    return layer.recover_nulls()
