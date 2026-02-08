"""Modelos de domínio - entidades e value objects."""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional


class DocumentType(Enum):
    """Tipos de documentos suportados."""

    CNPJ = "cnpj"
    CONTRATO_SOCIAL = "contrato_social"
    CNDT = "cndt"
    OUTROS = "outros"


@dataclass(frozen=True)
class DataRecord:
    """
    Entidade de domínio representando um registro de dados.

    Esta é uma entidade imutável que encapsula as regras de negócio
    relacionadas aos dados processados.
    """

    id: str
    cnpj: str
    document_type: DocumentType
    month: int
    year: int
    raw_data: dict
    processed_data: Optional[dict] = None
    created_at: Optional[datetime] = None
    processed_at: Optional[datetime] = None

    def __post_init__(self):
        """Validação de regras de negócio."""
        if not self.id:
            raise ValueError("ID não pode ser vazio")
        if not self.cnpj or len(self.cnpj) != 14:
            raise ValueError("CNPJ deve ter exatamente 14 caracteres")
        if not (1 <= self.month <= 12):
            raise ValueError("Mês deve estar entre 1 e 12")
        if not (2000 <= self.year <= 2100):
            raise ValueError("Ano deve estar entre 2000 e 2100")
        if not self.raw_data:
            raise ValueError("Dados brutos não podem ser vazios")

    def is_expired(self, current_date: datetime) -> bool:
        """
        Verifica se o documento está expirado baseado na data de criação.

        Regra de negócio: documentos com mais de 365 dias são considerados expirados.
        """
        if not self.created_at:
            return False
        days_diff = (current_date - self.created_at).days
        return days_diff > 365

    def get_age_days(self, current_date: datetime) -> int:
        """Retorna a idade do documento em dias."""
        if not self.created_at:
            return 0
        return (current_date - self.created_at).days

