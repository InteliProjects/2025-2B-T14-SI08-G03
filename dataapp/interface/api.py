"""API FastAPI para o DataApp."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from starlette.exceptions import HTTPException as StarletteHTTPException

from dataapp.application.use_cases import GetRecordsUseCase, ProcessDataUseCase
from dataapp.domain.models import DocumentType
from dataapp.infrastructure.config import Settings
from dataapp.infrastructure.repositories import (
    MinIOStorageRepository,
    PostgresDataRepository,
)

# Configurações globais
settings = Settings()

# Repositórios (singleton pattern)
data_repository = PostgresDataRepository(settings)
storage_repository = MinIOStorageRepository(settings)

# Casos de uso
process_use_case = ProcessDataUseCase(data_repository, storage_repository)
get_records_use_case = GetRecordsUseCase(data_repository)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gerencia o ciclo de vida da aplicação."""
    # Startup: inicializar conexões, criar buckets, etc.
    yield
    # Shutdown: fechar conexões, limpar recursos


app = FastAPI(
    title="DataApp API",
    description="API para processamento de dados com arquitetura em camadas",
    version="0.1.0",
    lifespan=lifespan,
)


# Modelos Pydantic para request/response
class ProcessDataRequest(BaseModel):
    """Request para processar dados."""

    cnpj: str = Field(..., description="CNPJ do registro")
    document_type: str = Field(..., description="Tipo de documento")
    month: int = Field(..., ge=1, le=12, description="Mês (1-12)")
    year: int = Field(..., ge=2000, le=2100, description="Ano (2000-2100)")
    raw_data: dict = Field(..., description="Dados brutos")


class ProcessDataResponse(BaseModel):
    """Response do processamento."""

    id: str
    cnpj: str
    document_type: str
    status: str
    processed_at: str


@app.get("/health")
async def health_check():
    """Endpoint de health check."""
    return {
        "status": "healthy",
        "service": "dataapp-api",
        "version": "0.1.0",
    }


@app.post("/process", response_model=ProcessDataResponse)
async def process_data(request: ProcessDataRequest):
    """
    Processa dados brutos.

    Recebe dados brutos, valida, processa usando regras de negócio
    e salva no repositório.
    """
    # Converter string para enum
    try:
        doc_type = DocumentType(request.document_type.lower())
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Tipo de documento inválido. Opções: {[dt.value for dt in DocumentType]}",
        )

    # Executar caso de uso
    try:
        record = await process_use_case.execute(
            cnpj=request.cnpj,
            document_type=doc_type,
            month=request.month,
            year=request.year,
            raw_data=request.raw_data,
        )

        return ProcessDataResponse(
            id=record.id,
            cnpj=record.cnpj,
            document_type=record.document_type.value,
            status=record.processed_data.get("status", "unknown") if record.processed_data else "unknown",
            processed_at=record.processed_at.isoformat() if record.processed_at else "",
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro interno: {str(e)}")


@app.get("/records")
async def get_records(
    cnpj: str | None = None,
    month: int | None = None,
    year: int | None = None,
    limit: int = 100,
    offset: int = 0,
):
    """
    Busca registros com filtros opcionais.

    Retorna registros processados com métricas agregadas.
    """
    try:
        result = await get_records_use_case.execute(
            cnpj=cnpj,
            month=month,
            year=year,
            limit=limit,
            offset=offset,
        )
        return JSONResponse(content=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro interno: {str(e)}")


@app.get("/records/{record_id}")
async def get_record_by_id(record_id: str):
    """Busca um registro específico por ID."""
    record = await data_repository.get_by_id(record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Registro não encontrado")

    return {
        "id": record.id,
        "cnpj": record.cnpj,
        "document_type": record.document_type.value,
        "month": record.month,
        "year": record.year,
        "processed_data": record.processed_data,
        "created_at": record.created_at.isoformat() if record.created_at else None,
    }


def main():
    """Função principal para executar a API."""
    import uvicorn

    uvicorn.run(
        "dataapp.interface.api:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload,
    )


if __name__ == "__main__":
    main()

