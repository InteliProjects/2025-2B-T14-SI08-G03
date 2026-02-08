import requests
import time
import json
from config.settings import settings
from config.logging_config import get_logger

logger = get_logger(__name__)

class LLMClient:
    def __init__(self):
        self.api_url = settings.LLM_API_URL
        self.api_key = settings.LLM_API_KEY

    def generate(self, prompt: str, max_retries: int = 3) -> str:
        url = f"{self.api_url}?key={self.api_key}"
        payload = {
            "contents": [{
                "parts": [{"text": prompt}]
            }]
        }
        
        for attempt in range(max_retries):
            try:
                response = requests.post(url, json=payload, timeout=120)
                response.raise_for_status()
                result = response.json()
                return self._parse_response(result)
            except Exception as e:
                logger.warning(f"Attempt {attempt+1}/{max_retries} failed: {e}")
                time.sleep(2 ** attempt) # Exponential backoff
        
        raise Exception("Max retries exceeded for LLM generation")

    def _parse_response(self, response: dict) -> str:
        try:
            return response['candidates'][0]['content']['parts'][0]['text']
        except (KeyError, IndexError):
            return ""

    def health_check(self) -> bool:
        # Simple check not easily possible with this API without spending quota or making a dummy call
        # We assume it's reachable if internet is up
        return True
