"""Testes para a camada de domínio."""

import pytest
from datetime import datetime, timedelta

from dataapp.domain.models import DataRecord, DocumentType
from dataapp.domain.services import DataProcessor


def test_data_record_creation(sample_data_record):
    """Testa a criação de um registro de dados."""
    assert sample_data_record.id == "test-id-123"
    assert sample_data_record.cnpj == "12345678000190"
    assert sample_data_record.document_type == DocumentType.CNPJ
    assert sample_data_record.month == 11
    assert sample_data_record.year == 2025


def test_data_record_validation():
    """Testa validações de criação de registro."""
    # CNPJ inválido (tamanho errado)
    with pytest.raises(ValueError, match="CNPJ deve ter exatamente 14 caracteres"):
        DataRecord(
            id="test-1",
            cnpj="123",
            document_type=DocumentType.CNPJ,
            month=11,
            year=2025,
            raw_data={"test": "data"},
        )

    # Mês inválido
    with pytest.raises(ValueError, match="Mês deve estar entre 1 e 12"):
        DataRecord(
            id="test-2",
            cnpj="12345678000190",
            document_type=DocumentType.CNPJ,
            month=13,
            year=2025,
            raw_data={"test": "data"},
        )

    # Ano inválido
    with pytest.raises(ValueError, match="Ano deve estar entre 2000 e 2100"):
        DataRecord(
            id="test-3",
            cnpj="12345678000190",
            document_type=DocumentType.CNPJ,
            month=11,
            year=1999,
            raw_data={"test": "data"},
        )

    # Dados brutos vazios
    with pytest.raises(ValueError, match="Dados brutos não podem ser vazios"):
        DataRecord(
            id="test-4",
            cnpj="12345678000190",
            document_type=DocumentType.CNPJ,
            month=11,
            year=2025,
            raw_data={},
        )


def test_data_record_is_expired(sample_data_record):
    """Testa verificação de expiração de documento."""
    # Documento recente (não expirado)
    current_date = sample_data_record.created_at + timedelta(days=100)
    assert not sample_data_record.is_expired(current_date)

    # Documento expirado (mais de 365 dias)
    expired_date = sample_data_record.created_at + timedelta(days=400)
    assert sample_data_record.is_expired(expired_date)


def test_data_record_get_age_days(sample_data_record):
    """Testa cálculo de idade do documento em dias."""
    current_date = sample_data_record.created_at + timedelta(days=50)
    age = sample_data_record.get_age_days(current_date)
    assert age == 50


def test_domain_service_process(sample_raw_data):
    """Testa processamento de dados brutos pelo serviço de domínio."""
    processor = DataProcessor()

    # Processar dados CNPJ
    processed = processor.process_raw_data(sample_raw_data, DocumentType.CNPJ)

    assert processed["document_type"] == "cnpj"
    assert "status" in processed
    assert "metadata" in processed
    assert "processed_at" in processed
    assert processed["metadata"]["priority"] == "high"
    assert processed["metadata"]["requires_validation"] is True


def test_domain_service_aggregate_records(sample_data_record):
    """Testa agregação de registros."""
    processor = DataProcessor()

    # Criar múltiplos registros
    records = [
        sample_data_record,
        DataRecord(
            id="test-2",
            cnpj="98765432000111",
            document_type=DocumentType.CONTRATO_SOCIAL,
            month=10,
            year=2025,
            raw_data={"test": "data"},
            created_at=datetime(2024, 1, 1),  # Mais de 365 dias atrás
        ),
        DataRecord(
            id="test-3",
            cnpj="11111111000111",
            document_type=DocumentType.CNDT,
            month=9,
            year=2025,
            raw_data={"test": "data"},
            created_at=datetime(2025, 9, 1),
        ),
    ]

    aggregated = processor.aggregate_records(records)

    assert aggregated["total"] == 3
    assert "cnpj" in aggregated["by_type"]
    assert "contrato_social" in aggregated["by_type"]
    assert "cndt" in aggregated["by_type"]
    assert aggregated["expired_count"] >= 0
    assert "average_age_days" in aggregated


def test_domain_service_validate_cnpj():
    """Testa validação de CNPJ."""
    processor = DataProcessor()

    # CNPJ válido (formato correto)
    assert processor.validate_cnpj("11222333000181") is True

    # CNPJ inválido (tamanho errado)
    assert processor.validate_cnpj("123") is False

    # CNPJ inválido (todos dígitos iguais)
    assert processor.validate_cnpj("11111111111111") is False

    # CNPJ inválido (dígitos verificadores incorretos)
    assert processor.validate_cnpj("11222333000100") is False

