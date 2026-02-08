"""Portas (interfaces) para a camada de infraestrutura."""

from abc import ABC, abstractmethod
from typing import List, Optional

from dataapp.domain.models import DataRecord, DocumentType


class IDataRepository(ABC):
    """
    Interface para repositório de dados.

    Define o contrato que implementações concretas devem seguir.
    """

    @abstractmethod
    async def save(self, record: DataRecord) -> DataRecord:
        """
        Salva um registro de dados.

        Args:
            record: Registro a ser salvo

        Returns:
            Registro salvo com ID gerado
        """
        pass

    @abstractmethod
    async def get_by_id(self, record_id: str) -> Optional[DataRecord]:
        """
        Busca um registro por ID.

        Args:
            record_id: ID do registro

        Returns:
            Registro encontrado ou None
        """
        pass

    @abstractmethod
    async def get_by_cnpj(
        self, cnpj: str, month: Optional[int] = None, year: Optional[int] = None
    ) -> List[DataRecord]:
        """
        Busca registros por CNPJ, opcionalmente filtrados por mês/ano.

        Args:
            cnpj: CNPJ para busca
            month: Mês opcional
            year: Ano opcional

        Returns:
            Lista de registros encontrados
        """
        pass

    @abstractmethod
    async def get_all(self, limit: int = 100, offset: int = 0) -> List[DataRecord]:
        """
        Busca todos os registros com paginação.

        Args:
            limit: Limite de registros
            offset: Offset para paginação

        Returns:
            Lista de registros
        """
        pass

    @abstractmethod
    async def delete(self, record_id: str) -> bool:
        """
        Deleta um registro por ID.

        Args:
            record_id: ID do registro

        Returns:
            True se deletado com sucesso
        """
        pass


class IStorageRepository(ABC):
    """
    Interface para repositório de armazenamento (MinIO, S3, etc).

    Define o contrato para armazenamento de arquivos e objetos.
    """

    @abstractmethod
    async def upload_file(self, bucket: str, key: str, content: bytes) -> str:
        """
        Faz upload de um arquivo.

        Args:
            bucket: Nome do bucket
            key: Chave/identificador do arquivo
            content: Conteúdo do arquivo em bytes

        Returns:
            URL ou path do arquivo salvo
        """
        pass

    @abstractmethod
    async def download_file(self, bucket: str, key: str) -> bytes:
        """
        Faz download de um arquivo.

        Args:
            bucket: Nome do bucket
            key: Chave/identificador do arquivo

        Returns:
            Conteúdo do arquivo em bytes
        """
        pass

    @abstractmethod
    async def delete_file(self, bucket: str, key: str) -> bool:
        """
        Deleta um arquivo.

        Args:
            bucket: Nome do bucket
            key: Chave/identificador do arquivo

        Returns:
            True se deletado com sucesso
        """
        pass

    @abstractmethod
    async def file_exists(self, bucket: str, key: str) -> bool:
        """
        Verifica se um arquivo existe.

        Args:
            bucket: Nome do bucket
            key: Chave/identificador do arquivo

        Returns:
            True se o arquivo existe
        """
        pass

