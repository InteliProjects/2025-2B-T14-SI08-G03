"""Testes para a camada de interface."""

import pytest
from fastapi.testclient import TestClient

from dataapp.interface.api import app


@pytest.fixture
def client():
    """Fixture para cliente de teste da API."""
    return TestClient(app)


@pytest.fixture
def valid_payload():
    """Fixture que retorna um payload válido para testes."""
    return {
        "cnpj": "11.222.333/0001-81",
        "document_type": "cnpj",
        "month": 11,
        "year": 2025,
        "raw_data": {
            "cnpj": "11.222.333/0001-81",
            "data": "2025-11-01",
            "nome": "Empresa Teste LTDA",
        },
    }


def test_health_endpoint(client):
    """Testa o endpoint de health check."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "dataapp-api"
    assert "version" in data


def test_process_endpoint(client, valid_payload):
    """Testa o endpoint de processamento de dados."""
    response = client.post("/process", json=valid_payload)
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert data["cnpj"] == "11222333000181"  # CNPJ limpo
    assert data["document_type"] == "cnpj"
    assert "status" in data
    assert "processed_at" in data


def test_process_endpoint_invalid_document_type(client):
    """Testa endpoint com tipo de documento inválido."""
    payload = {
        "cnpj": "11.222.333/0001-81",
        "document_type": "invalid_type",
        "month": 11,
        "year": 2025,
        "raw_data": {"test": "data"},
    }

    response = client.post("/process", json=payload)
    assert response.status_code == 400
    assert "Tipo de documento inválido" in response.json()["detail"]


def test_process_endpoint_invalid_cnpj(client):
    """Testa endpoint com CNPJ inválido."""
    payload = {
        "cnpj": "123",
        "document_type": "cnpj",
        "month": 11,
        "year": 2025,
        "raw_data": {"test": "data"},
    }

    response = client.post("/process", json=payload)
    assert response.status_code == 400
    assert "CNPJ inválido" in response.json()["detail"]


def test_get_records_endpoint(client):
    """Testa o endpoint de busca de registros."""
    # Primeiro, criar um registro
    payload = {
        "cnpj": "12.345.678/0001-90",
        "document_type": "cnpj",
        "month": 11,
        "year": 2025,
        "raw_data": {"test": "data"},
    }
    client.post("/process", json=payload)

    # Buscar registros
    response = client.get("/records")
    assert response.status_code == 200
    data = response.json()
    assert "records" in data
    assert "metrics" in data
    assert "pagination" in data
    assert isinstance(data["records"], list)


def test_get_records_endpoint_with_filters(client):
    """Testa endpoint de busca com filtros."""
    # Criar registros
    for i in range(3):
        payload = {
            "cnpj": "11.222.333/0001-81",
            "document_type": "cnpj",
            "month": 11,
            "year": 2025,
            "raw_data": {"index": i},
        }
        client.post("/process", json=payload)

    # Buscar com filtro de CNPJ
    response = client.get("/records?cnpj=11.222.333/0001-81")
    assert response.status_code == 200
    data = response.json()
    assert len(data["records"]) >= 1

    # Buscar com filtro de mês
    response = client.get("/records?month=11")
    assert response.status_code == 200
    data = response.json()
    assert len(data["records"]) >= 1


def test_get_record_by_id_endpoint(client):
    """Testa o endpoint de busca por ID."""
    # Criar um registro
    payload = {
        "cnpj": "11.222.333/0001-81",
        "document_type": "cnpj",
        "month": 11,
        "year": 2025,
        "raw_data": {"test": "data"},
    }
    create_response = client.post("/process", json=payload)
    record_id = create_response.json()["id"]

    # Buscar por ID
    response = client.get(f"/records/{record_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == record_id
    assert data["cnpj"] == "11222333000181"


def test_get_record_by_id_not_found(client):
    """Testa busca por ID inexistente."""
    response = client.get("/records/non-existent-id")
    assert response.status_code == 404
    assert "não encontrado" in response.json()["detail"].lower()


def test_get_records_endpoint_pagination(client):
    """Testa paginação no endpoint de busca."""
    # Criar múltiplos registros
    for i in range(5):
        payload = {
            "cnpj": "11.222.333/0001-81",
            "document_type": "cnpj",
            "month": 11,
            "year": 2025,
            "raw_data": {"index": i},
        }
        client.post("/process", json=payload)

    # Primeira página
    response1 = client.get("/records?limit=2&offset=0")
    assert response1.status_code == 200
    data1 = response1.json()
    assert len(data1["records"]) <= 2

    # Segunda página
    response2 = client.get("/records?limit=2&offset=2")
    assert response2.status_code == 200
    data2 = response2.json()
    assert len(data2["records"]) <= 2

