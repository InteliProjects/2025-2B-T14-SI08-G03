"""Configurações e fixtures compartilhadas para testes."""

import pytest
from datetime import datetime

from dataapp.domain.models import DataRecord, DocumentType
from dataapp.infrastructure.config import Settings
from dataapp.infrastructure.repositories import (
    MinIOStorageRepository,
    PostgresDataRepository,
    RedisCacheRepository,
)


@pytest.fixture
def settings():
    """Fixture para configurações de teste."""
    return Settings()


@pytest.fixture
def data_repository(settings):
    """Fixture para repositório de dados."""
    return PostgresDataRepository(settings)


@pytest.fixture
def storage_repository(settings):
    """Fixture para repositório de armazenamento."""
    return MinIOStorageRepository(settings)


@pytest.fixture
def cache_repository(settings):
    """Fixture para repositório de cache."""
    return RedisCacheRepository(settings)


@pytest.fixture
def sample_data_record():
    """Fixture para um registro de dados de exemplo."""
    return DataRecord(
        id="test-id-123",
        cnpj="12345678000190",
        document_type=DocumentType.CNPJ,
        month=11,
        year=2025,
        raw_data={"cnpj": "12.345.678/0001-90", "data": "2025-11-01"},
        processed_data={"status": "valid", "document_type": "cnpj"},
        created_at=datetime(2025, 11, 1, 10, 0, 0),
        processed_at=datetime(2025, 11, 1, 10, 0, 0),
    )


@pytest.fixture
def sample_raw_data():
    """Fixture para dados brutos de exemplo."""
    return {
        "cnpj": "12.345.678/0001-90",
        "data": "2025-11-01",
        "nome": "Empresa Teste LTDA",
    }

