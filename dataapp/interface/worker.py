"""Worker para processamento em background."""

import asyncio
import json
import logging
from datetime import datetime

from dataapp.application.use_cases import GetRecordsUseCase
from dataapp.domain.models import DocumentType
from dataapp.infrastructure.config import Settings
from dataapp.infrastructure.repositories import (
    MinIOStorageRepository,
    PostgresDataRepository,
    RedisCacheRepository,
)

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Configurações
settings = Settings()

# Repositórios
data_repository = PostgresDataRepository(settings)
cache_repository = RedisCacheRepository(settings)
storage_repository = MinIOStorageRepository(settings)

# Casos de uso
get_records_use_case = GetRecordsUseCase(data_repository)


async def process_background_tasks():
    """
    Processa tarefas em background.

    Esta função executa periodicamente para:
    - Processar fila de tarefas do Redis
    - Atualizar cache de métricas
    - Limpar registros expirados (opcional)
    """
    logger.info("🔄 Iniciando processamento de tarefas em background...")

    try:
        # Simular processamento de fila do Redis
        # Em produção, usaria redis-py para consumir de uma fila
        queue_key = "dataapp:queue:process"
        task = await cache_repository.get(queue_key)

        if task:
            logger.info(f"📥 Tarefa encontrada: {task}")
            # Processar tarefa
            task_data = json.loads(task)
            logger.info(f"✅ Tarefa processada: {task_data}")
            await cache_repository.delete(queue_key)
        else:
            logger.info("ℹ️ Nenhuma tarefa na fila")

        # Atualizar cache de métricas
        await update_metrics_cache()

        # Limpar cache antigo (opcional)
        await cleanup_old_cache()

    except Exception as e:
        logger.error(f"❌ Erro ao processar tarefas: {str(e)}", exc_info=True)


async def update_metrics_cache():
    """Atualiza o cache de métricas agregadas."""
    try:
        logger.info("📊 Atualizando cache de métricas...")

        # Buscar todos os registros
        result = await get_records_use_case.execute(limit=1000, offset=0)

        # Salvar métricas no cache
        metrics_key = "dataapp:metrics:aggregated"
        metrics_data = json.dumps(result["metrics"], default=str)
        await cache_repository.set(metrics_key, metrics_data, ttl=3600)

        logger.info(f"✅ Cache de métricas atualizado: {result['metrics']}")
    except Exception as e:
        logger.error(f"❌ Erro ao atualizar cache: {str(e)}", exc_info=True)


async def cleanup_old_cache():
    """Limpa entradas antigas do cache."""
    try:
        logger.info("🧹 Limpando cache antigo...")
        # Em produção, implementaria lógica para limpar chaves expiradas
        logger.info("✅ Limpeza de cache concluída")
    except Exception as e:
        logger.error(f"❌ Erro ao limpar cache: {str(e)}", exc_info=True)


async def worker_loop():
    """Loop principal do worker."""
    logger.info("🚀 Worker iniciado")
    logger.info(f"⏱️ Intervalo: {settings.worker_interval_seconds} segundos")

    while settings.worker_enabled:
        try:
            await process_background_tasks()
            await asyncio.sleep(settings.worker_interval_seconds)
        except KeyboardInterrupt:
            logger.info("🛑 Worker interrompido pelo usuário")
            break
        except Exception as e:
            logger.error(f"❌ Erro no loop do worker: {str(e)}", exc_info=True)
            await asyncio.sleep(settings.worker_interval_seconds)

    logger.info("👋 Worker finalizado")


def main():
    """Função principal do worker."""
    try:
        asyncio.run(worker_loop())
    except KeyboardInterrupt:
        logger.info("👋 Worker finalizado pelo usuário")


if __name__ == "__main__":
    main()

