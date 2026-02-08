# Dockerfile para o DataApp com suporte a testes
FROM python:3.12-slim

# Variáveis de ambiente
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Instalar dependências do sistema
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Instalar Poetry
RUN pip install poetry==1.7.1

# Configurar Poetry
ENV POETRY_NO_INTERACTION=1 \
    POETRY_VENV_IN_PROJECT=1 \
    POETRY_CACHE_DIR=/tmp/poetry_cache

# Definir diretório de trabalho
WORKDIR /app

# Copiar arquivos de configuração
COPY pyproject.toml poetry.lock* ./

# Instalar dependências (incluindo dev para testes)
RUN poetry install && rm -rf $POETRY_CACHE_DIR

# Copiar código da aplicação
COPY dataapp/ ./dataapp/
COPY src/ ./src/
COPY tests/ ./tests/

# Expor porta da API
EXPOSE 8000

# Comando padrão: rodar testes com cobertura
CMD ["poetry", "run", "pytest", "--cov=src/etl_utils", "--cov-report=term-missing", "--cov-report=html", "tests/"]

