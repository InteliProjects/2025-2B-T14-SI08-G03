"""Serviços de domínio - lógica de negócio pura."""

from datetime import datetime
from typing import Dict, List

from dataapp.domain.models import DataRecord, DocumentType


class DataProcessor:
    """
    Serviço de domínio para processamento de dados.

    Contém a lógica de negócio pura, sem dependências externas.
    """

    @staticmethod
    def process_raw_data(raw_data: dict, document_type: DocumentType) -> dict:
        """
        Processa dados brutos aplicando regras de negócio.

        Args:
            raw_data: Dados brutos a serem processados
            document_type: Tipo de documento

        Returns:
            Dicionário com dados processados
        """
        processed = {
            "document_type": document_type.value,
            "status": "pending",
            "metadata": {},
        }

        # Regra de negócio: extrair CNPJ e validar formato
        if "cnpj" in raw_data:
            cnpj = str(raw_data["cnpj"]).replace(".", "").replace("/", "").replace("-", "")
            if len(cnpj) == 14 and cnpj.isdigit():
                processed["cnpj"] = cnpj
                processed["status"] = "valid"
            else:
                processed["status"] = "invalid_cnpj"
                processed["error"] = "CNPJ inválido"

        # Regra de negócio: extrair data se disponível
        if "data" in raw_data or "date" in raw_data:
            date_str = raw_data.get("data") or raw_data.get("date")
            try:
                if isinstance(date_str, str):
                    # Tentar parsear diferentes formatos
                    for fmt in ["%Y-%m-%d", "%d/%m/%Y", "%Y-%m-%d %H:%M:%S"]:
                        try:
                            parsed_date = datetime.strptime(date_str, fmt)
                            processed["metadata"]["parsed_date"] = parsed_date.isoformat()
                            break
                        except ValueError:
                            continue
            except Exception:
                pass

        # Regra de negócio: calcular métricas baseadas no tipo de documento
        if document_type == DocumentType.CNPJ:
            processed["metadata"]["requires_validation"] = True
            processed["metadata"]["priority"] = "high"
        elif document_type == DocumentType.CONTRATO_SOCIAL:
            processed["metadata"]["requires_validation"] = True
            processed["metadata"]["priority"] = "critical"
        elif document_type == DocumentType.CNDT:
            processed["metadata"]["requires_validation"] = False
            processed["metadata"]["priority"] = "medium"

        # Adicionar timestamp de processamento
        processed["processed_at"] = datetime.utcnow().isoformat()

        return processed

    @staticmethod
    def aggregate_records(records: List[DataRecord]) -> Dict[str, any]:
        """
        Agrega múltiplos registros calculando métricas de negócio.

        Args:
            records: Lista de registros de dados

        Returns:
            Dicionário com métricas agregadas
        """
        if not records:
            return {
                "total": 0,
                "by_type": {},
                "expired_count": 0,
                "average_age_days": 0,
            }

        current_date = datetime.utcnow()
        by_type = {}
        expired_count = 0
        total_age = 0
        valid_count = 0

        for record in records:
            # Contagem por tipo
            doc_type = record.document_type.value
            by_type[doc_type] = by_type.get(doc_type, 0) + 1

            # Contagem de expirados
            if record.is_expired(current_date):
                expired_count += 1

            # Idade média
            age = record.get_age_days(current_date)
            if age > 0:
                total_age += age
                valid_count += 1

        average_age = total_age / valid_count if valid_count > 0 else 0

        return {
            "total": len(records),
            "by_type": by_type,
            "expired_count": expired_count,
            "expired_percentage": (expired_count / len(records) * 100) if records else 0,
            "average_age_days": round(average_age, 2),
        }

    @staticmethod
    def validate_cnpj(cnpj: str) -> bool:
        """
        Valida CNPJ usando algoritmo de validação.

        Args:
            cnpj: CNPJ a ser validado (apenas números)

        Returns:
            True se válido, False caso contrário
        """
        if not cnpj or len(cnpj) != 14:
            return False

        if not cnpj.isdigit():
            return False

        # Verificar se todos os dígitos são iguais (CNPJ inválido)
        if len(set(cnpj)) == 1:
            return False

        # Algoritmo de validação de CNPJ
        try:
            def calculate_digit(cnpj: str, weights: List[int]) -> int:
                total = sum(int(cnpj[i]) * weights[i] for i in range(len(weights)))
                remainder = total % 11
                return 0 if remainder < 2 else 11 - remainder

            weights_1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
            weights_2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]

            digit_1 = calculate_digit(cnpj[:12], weights_1)
            if int(cnpj[12]) != digit_1:
                return False

            digit_2 = calculate_digit(cnpj[:13], weights_2)
            if int(cnpj[13]) != digit_2:
                return False

            return True
        except (ValueError, IndexError):
            # Em caso de erro, retorna False
            return False

