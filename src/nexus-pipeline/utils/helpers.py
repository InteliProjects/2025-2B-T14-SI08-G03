import re
import hashlib
from datetime import datetime
from decimal import Decimal
import json
from typing import Optional, Dict, Any

def clean_cnpj(val: str) -> str:
    """Remove caracteres não numéricos do CNPJ."""
    if not val:
        return ""
    return ''.join(filter(str.isdigit, str(val)))

def generate_hash_id(value: str, modulo: int = 10**15) -> int:
    """Gera ID único numérico via SHA256 com modulo."""
    if not value:
        return 0
    return int(hashlib.sha256(str(value).encode('utf-8')).hexdigest(), 16) % modulo

def parse_date(date_str: str) -> Optional[datetime]:
    """Parser robusto de datas (múltiplos formatos)."""
    if not date_str:
        return None
    
    # Handle pandas timestamp or similar objects if passed (though we avoid pandas here)
    if hasattr(date_str, 'strftime'):
        return date_str

    clean_date = str(date_str).strip().split(' ')[0]
    formats = [
        "%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d", "%d-%m-%Y", 
        "%Y-%m-%dT%H:%M:%S", "%d.%m.%Y"
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(clean_date, fmt)
        except ValueError:
            continue
    return None

def safe_decimal(val: Any) -> float:
    """Converte strings monetárias para float."""
    if not val:
        return 0.0
    
    if isinstance(val, (int, float)):
        return float(val)
        
    s = str(val).strip()
    # Remove currency symbol and thousands separator
    s = s.replace('R$', '').replace(' ', '')
    s = s.replace('.', '').replace(',', '.')
    
    try:
        return float(s)
    except ValueError:
        return 0.0

def get_region(uf: str) -> str:
    """Retorna região do Brasil pela UF."""
    REGION_MAP = {
        'AC': 'Norte', 'AL': 'Nordeste', 'AP': 'Norte', 'AM': 'Norte', 'BA': 'Nordeste',
        'CE': 'Nordeste', 'DF': 'Centro-Oeste', 'ES': 'Sudeste', 'GO': 'Centro-Oeste',
        'MA': 'Nordeste', 'MT': 'Centro-Oeste', 'MS': 'Centro-Oeste', 'MG': 'Sudeste',
        'PA': 'Norte', 'PB': 'Nordeste', 'PR': 'Sul', 'PE': 'Nordeste', 'PI': 'Nordeste',
        'RJ': 'Sudeste', 'RN': 'Nordeste', 'RS': 'Sul', 'RO': 'Norte', 'RR': 'Norte',
        'SC': 'Sul', 'SP': 'Sudeste', 'SE': 'Nordeste', 'TO': 'Norte'
    }
    return REGION_MAP.get(str(uf).upper().strip()[:2], 'Desconhecida')

def clean_llm_json(response_text: str) -> Dict[str, Any]:
    """Extrai e limpa JSON da resposta LLM."""
    try:
        # Try to find JSON block
        match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if match:
            json_str = match.group(0)
            return json.loads(json_str)
        return json.loads(response_text)
    except json.JSONDecodeError:
        return {}

def validate_extracted_data(data: Dict[str, Any], min_fields: int = 3) -> bool:
    """Valida dados extraídos."""
    if not data:
        return False
    
    non_empty_fields = sum(1 for v in data.values() if v)
    return non_empty_fields >= min_fields
