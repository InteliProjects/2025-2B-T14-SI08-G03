"""Testes para a camada de aplicação."""

import pytest
from datetime import datetime

from dataapp.application.use_cases import GetRecordsUseCase, ProcessDataUseCase
from dataapp.domain.models import DocumentType
from dataapp.infrastructure.repositories import (
    MinIOStorageRepository,
    PostgresDataRepository,
)


@pytest.mark.asyncio
async def test_process_data_use_case(data_repository, storage_repository):
    """Testa o caso de uso de processamento de dados."""
    use_case = ProcessDataUseCase(data_repository, storage_repository)

    raw_data = {
        "cnpj": "11.222.333/0001-81",
        "data": "2025-11-01",
        "nome": "Empresa Teste",
    }

    record = await use_case.execute(
        cnpj="11.222.333/0001-81",
        document_type=DocumentType.CNPJ,
        month=11,
        year=2025,
        raw_data=raw_data,
    )

    assert record.id is not None
    assert record.cnpj == "11222333000181"  # CNPJ limpo
    assert record.document_type == DocumentType.CNPJ
    assert record.month == 11
    assert record.year == 2025
    assert record.processed_data is not None
    assert record.created_at is not None
    assert record.processed_at is not None


@pytest.mark.asyncio
async def test_process_data_use_case_invalid_cnpj(data_repository):
    """Testa caso de uso com CNPJ inválido."""
    use_case = ProcessDataUseCase(data_repository)

    with pytest.raises(ValueError, match="CNPJ inválido"):
        await use_case.execute(
            cnpj="123",
            document_type=DocumentType.CNPJ,
            month=11,
            year=2025,
            raw_data={"test": "data"},
        )


@pytest.mark.asyncio
async def test_process_data_use_case_with_mock_repository(data_repository):
    """Testa caso de uso com repositório mock."""
    use_case = ProcessDataUseCase(data_repository)

    # Processar múltiplos registros
    records = []
    for i in range(3):
        record = await use_case.execute(
            cnpj="11222333000181",
            document_type=DocumentType.CNPJ,
            month=11,
            year=2025,
            raw_data={"index": i, "test": "data"},
        )
        records.append(record)

    # Verificar que todos foram salvos
    assert len(records) == 3
    for record in records:
        assert record.id is not None
        saved = await data_repository.get_by_id(record.id)
        assert saved is not None
        assert saved.id == record.id


@pytest.mark.asyncio
async def test_get_records_use_case(data_repository):
    """Testa o caso de uso de busca de registros."""
    use_case = GetRecordsUseCase(data_repository)

    # Criar alguns registros primeiro
    process_use_case = ProcessDataUseCase(data_repository)
    for i in range(5):
        await process_use_case.execute(
            cnpj="11222333000181",
            document_type=DocumentType.CNPJ,
            month=11,
            year=2025,
            raw_data={"index": i},
        )

    # Buscar todos os registros
    result = await use_case.execute(limit=10, offset=0)

    assert "records" in result
    assert "metrics" in result
    assert "pagination" in result
    assert len(result["records"]) > 0
    assert result["metrics"]["total"] > 0


@pytest.mark.asyncio
async def test_get_records_use_case_with_filters(data_repository):
    """Testa busca de registros com filtros."""
    use_case = GetRecordsUseCase(data_repository)

    # Criar registros com CNPJs diferentes
    process_use_case = ProcessDataUseCase(data_repository)
    await process_use_case.execute(
        cnpj="11222333000181",
        document_type=DocumentType.CNPJ,
        month=11,
        year=2025,
        raw_data={"test": "data1"},
    )
    await process_use_case.execute(
        cnpj="11222333000181",
        document_type=DocumentType.CNPJ,
        month=10,
        year=2025,
        raw_data={"test": "data2"},
    )

    # Buscar por CNPJ específico
    result = await use_case.execute(cnpj="11222333000181")

    assert len(result["records"]) >= 1
    for record in result["records"]:
        assert record["cnpj"] == "11222333000181"


@pytest.mark.asyncio
async def test_get_records_use_case_pagination(data_repository):
    """Testa paginação na busca de registros."""
    use_case = GetRecordsUseCase(data_repository)

    # Criar múltiplos registros
    process_use_case = ProcessDataUseCase(data_repository)
    for i in range(10):
        await process_use_case.execute(
            cnpj="11222333000181",
            document_type=DocumentType.CNPJ,
            month=11,
            year=2025,
            raw_data={"index": i},
        )

    # Primeira página
    result1 = await use_case.execute(limit=5, offset=0)
    assert len(result1["records"]) <= 5

    # Segunda página
    result2 = await use_case.execute(limit=5, offset=5)
    assert len(result2["records"]) <= 5

    # Verificar que são registros diferentes
    ids1 = {r["id"] for r in result1["records"]}
    ids2 = {r["id"] for r in result2["records"]}
    assert ids1.isdisjoint(ids2)  # Não devem ter IDs em comum

