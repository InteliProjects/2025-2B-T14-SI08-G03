"""CLI para o DataApp."""

import asyncio
import json
import sys

import click

from dataapp.application.use_cases import GetRecordsUseCase, ProcessDataUseCase
from dataapp.domain.models import DocumentType
from dataapp.infrastructure.config import Settings
from dataapp.infrastructure.repositories import (
    MinIOStorageRepository,
    PostgresDataRepository,
)

# Configurações
settings = Settings()

# Repositórios
data_repository = PostgresDataRepository(settings)
storage_repository = MinIOStorageRepository(settings)

# Casos de uso
process_use_case = ProcessDataUseCase(data_repository, storage_repository)
get_records_use_case = GetRecordsUseCase(data_repository)


@click.group()
def cli():
    """DataApp CLI - Ferramenta de linha de comando para processamento de dados."""
    pass


@cli.command()
@click.option("--cnpj", required=True, help="CNPJ do registro")
@click.option(
    "--document-type",
    type=click.Choice([dt.value for dt in DocumentType], case_sensitive=False),
    required=True,
    help="Tipo de documento",
)
@click.option("--month", type=int, required=True, help="Mês (1-12)")
@click.option("--year", type=int, required=True, help="Ano (2000-2100)")
@click.option(
    "--data-file",
    type=click.Path(exists=True),
    help="Arquivo JSON com dados brutos",
)
@click.option("--data", help="Dados brutos como string JSON")
def process(cnpj, document_type, month, year, data_file, data):
    """Processa dados brutos."""
    try:
        # Carregar dados brutos
        if data_file:
            with open(data_file, "r", encoding="utf-8") as f:
                raw_data = json.load(f)
        elif data:
            raw_data = json.loads(data)
        else:
            raw_data = {}

        # Converter string para enum
        doc_type = DocumentType(document_type.lower())

        # Executar caso de uso
        async def run():
            record = await process_use_case.execute(
                cnpj=cnpj,
                document_type=doc_type,
                month=month,
                year=year,
                raw_data=raw_data,
            )
            return record

        record = asyncio.run(run())

        # Exibir resultado
        click.echo("✅ Dados processados com sucesso!")
        click.echo(f"ID: {record.id}")
        click.echo(f"CNPJ: {record.cnpj}")
        click.echo(f"Tipo: {record.document_type.value}")
        click.echo(f"Status: {record.processed_data.get('status', 'unknown') if record.processed_data else 'unknown'}")
    except Exception as e:
        click.echo(f"❌ Erro: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
@click.option("--cnpj", help="Filtrar por CNPJ")
@click.option("--month", type=int, help="Filtrar por mês")
@click.option("--year", type=int, help="Filtrar por ano")
@click.option("--limit", type=int, default=10, help="Limite de registros")
@click.option("--offset", type=int, default=0, help="Offset para paginação")
@click.option("--output", type=click.Choice(["json", "table"]), default="table", help="Formato de saída")
def list(cnpj, month, year, limit, offset, output):
    """Lista registros processados."""
    try:
        async def run():
            result = await get_records_use_case.execute(
                cnpj=cnpj,
                month=month,
                year=year,
                limit=limit,
                offset=offset,
            )
            return result

        result = asyncio.run(run())

        if output == "json":
            click.echo(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            # Formato tabela
            click.echo("\n📊 Registros:")
            click.echo("-" * 80)
            for record in result["records"]:
                click.echo(
                    f"ID: {record['id'][:8]}... | "
                    f"CNPJ: {record['cnpj']} | "
                    f"Tipo: {record['document_type']} | "
                    f"{record['month']:02d}/{record['year']}"
                )
            click.echo("-" * 80)
            click.echo(f"\n📈 Métricas:")
            click.echo(f"Total: {result['metrics']['total']}")
            click.echo(f"Por tipo: {result['metrics']['by_type']}")
            click.echo(f"Expirados: {result['metrics']['expired_count']}")
    except Exception as e:
        click.echo(f"❌ Erro: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("record_id")
def get(record_id):
    """Busca um registro específico por ID."""
    try:
        async def run():
            record = await data_repository.get_by_id(record_id)
            return record

        record = asyncio.run(run())

        if not record:
            click.echo(f"❌ Registro não encontrado: {record_id}", err=True)
            sys.exit(1)

        click.echo("📄 Registro encontrado:")
        click.echo(f"ID: {record.id}")
        click.echo(f"CNPJ: {record.cnpj}")
        click.echo(f"Tipo: {record.document_type.value}")
        click.echo(f"Mês/Ano: {record.month:02d}/{record.year}")
        click.echo(f"Criado em: {record.created_at}")
        if record.processed_data:
            click.echo(f"Dados processados: {json.dumps(record.processed_data, indent=2, ensure_ascii=False)}")
    except Exception as e:
        click.echo(f"❌ Erro: {str(e)}", err=True)
        sys.exit(1)


def main():
    """Função principal do CLI."""
    cli()


if __name__ == "__main__":
    main()

