"""Casos de uso da aplicação."""

from datetime import datetime
from typing import Dict, List, Optional
from uuid import uuid4

from dataapp.application.ports import IDataRepository, IStorageRepository
from dataapp.domain.models import DataRecord, DocumentType
from dataapp.domain.services import DataProcessor


class ProcessDataUseCase:
    """
    Caso de uso: Processar dados brutos.

    Orquestra o processamento de dados usando serviços de domínio
    e repositórios de infraestrutura.
    """

    def __init__(
        self,
        data_repository: IDataRepository,
        storage_repository: Optional[IStorageRepository] = None,
    ):
        """
        Inicializa o caso de uso.

        Args:
            data_repository: Repositório de dados
            storage_repository: Repositório de armazenamento (opcional)
        """
        self.data_repository = data_repository
        self.storage_repository = storage_repository
        self.processor = DataProcessor()

    async def execute(
        self,
        cnpj: str,
        document_type: DocumentType,
        month: int,
        year: int,
        raw_data: dict,
    ) -> DataRecord:
        """
        Executa o processamento de dados.

        Args:
            cnpj: CNPJ do registro
            document_type: Tipo de documento
            month: Mês
            year: Ano
            raw_data: Dados brutos

        Returns:
            Registro processado e salvo
        """
        # Validar CNPJ usando serviço de domínio
        cnpj_clean = cnpj.replace(".", "").replace("/", "").replace("-", "")
        if not self.processor.validate_cnpj(cnpj_clean):
            raise ValueError(f"CNPJ inválido: {cnpj}")

        # Processar dados usando serviço de domínio
        processed_data = self.processor.process_raw_data(raw_data, document_type)

        # Criar entidade de domínio
        record = DataRecord(
            id=str(uuid4()),
            cnpj=cnpj_clean,
            document_type=document_type,
            month=month,
            year=year,
            raw_data=raw_data,
            processed_data=processed_data,
            created_at=datetime.utcnow(),
            processed_at=datetime.utcnow(),
        )

        # Salvar usando repositório
        saved_record = await self.data_repository.save(record)

        # Opcionalmente, salvar arquivo no storage
        if self.storage_repository and "file_path" in raw_data:
            try:
                file_key = f"{saved_record.id}/{document_type.value}"
                # Aqui assumimos que o conteúdo do arquivo está em raw_data
                if "file_content" in raw_data:
                    await self.storage_repository.upload_file(
                        bucket="dataapp-files",
                        key=file_key,
                        content=raw_data["file_content"],
                    )
            except Exception:
                # Log error mas não falha o caso de uso
                pass

        return saved_record


class GetRecordsUseCase:
    """
    Caso de uso: Buscar registros.

    Orquestra a busca de registros com agregação de métricas.
    """

    def __init__(self, data_repository: IDataRepository):
        """
        Inicializa o caso de uso.

        Args:
            data_repository: Repositório de dados
        """
        self.data_repository = data_repository
        self.processor = DataProcessor()

    async def execute(
        self,
        cnpj: Optional[str] = None,
        month: Optional[int] = None,
        year: Optional[int] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> Dict[str, any]:
        """
        Executa a busca de registros.

        Args:
            cnpj: CNPJ opcional para filtrar
            month: Mês opcional para filtrar
            year: Ano opcional para filtrar
            limit: Limite de registros
            offset: Offset para paginação

        Returns:
            Dicionário com registros e métricas agregadas
        """
        # Buscar registros
        if cnpj:
            cnpj_clean = cnpj.replace(".", "").replace("/", "").replace("-", "")
            records = await self.data_repository.get_by_cnpj(
                cnpj_clean, month=month, year=year
            )
        else:
            records = await self.data_repository.get_all(limit=limit, offset=offset)

        # Calcular métricas usando serviço de domínio
        metrics = self.processor.aggregate_records(records)

        return {
            "records": [
                {
                    "id": r.id,
                    "cnpj": r.cnpj,
                    "document_type": r.document_type.value,
                    "month": r.month,
                    "year": r.year,
                    "processed_data": r.processed_data,
                    "created_at": r.created_at.isoformat() if r.created_at else None,
                }
                for r in records
            ],
            "metrics": metrics,
            "pagination": {
                "limit": limit,
                "offset": offset,
                "total": len(records),
            },
        }

