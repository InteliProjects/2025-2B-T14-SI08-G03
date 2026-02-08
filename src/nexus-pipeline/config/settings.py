import os
from typing import Dict, List, Optional
from pydantic import BaseSettings, Field

class Settings(BaseSettings):
    # MinIO (Internal Pipeline)
    MINIO_ENDPOINT: str = "minio:9000"
    MINIO_ACCESS_KEY: str
    MINIO_SECRET_KEY: str
    MINIO_SECURE: bool = False

    # MinIO (External Source)
    SOURCE_MINIO_ENDPOINT: str = "10.8.8.10:9000"
    SOURCE_MINIO_ACCESS_KEY: str = "20254si08"
    SOURCE_MINIO_SECRET_KEY: str = "20254si08"
    SOURCE_MINIO_BUCKET: str = "data"
    SOURCE_MINIO_PREFIX: str = "SKZ Oberle - Amostra DOCS"
    
    # Buckets
    BUCKET_BRONZE: str = "bronze"
    BUCKET_SILVER: str = "silver"
    BUCKET_GOLD: str = "gold"
    BUCKET_LANDING: str = "landing"

    # ClickHouse
    CLICKHOUSE_HOST: str = "10.8.8.10"
    CLICKHOUSE_PORT: int = 8123
    CLICKHOUSE_USER: str = "default"
    CLICKHOUSE_PASSWORD: str = "20254si08"
    CLICKHOUSE_DB: str = "db_nexus_deliverable_sprint_4"

    # LLM (Anonymous)
    LLM_API_URL: str = "https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent"
    LLM_API_KEY: str = "AIzaSyDUdtzui8h7kmo-buxKpkddBSoYJIIRvow"
    
    # Processing
    OCR_DPI: int = 300
    OCR_LANG: str = "por"
    
    # Document Schemas
    DOCUMENT_SCHEMAS: Dict[str, Dict[str, List[str]]] = {
        "CCM": {
            "fields": ["cnpj", "ccm_numero", "contribuinte", "pessoa_juridica", "tipo_unidade", 
                       "endereco", "bairro", "cep", "telefone", "inicio_funcionamento", 
                       "data_inscricao", "ccm_centralizador", "tipo_endereco", 
                       "numero_contribuinte_iptu", "ultima_atualizacao_cadastral", 
                       "codigo_tributo", "data_inicio_tributo", "descricao_tributo", 
                       "aliquota_imposto", "qtd_anuncios"]
        },
        "CND RFB": {
            "fields": ["numero_certidao", "cnpj", "tipo_certidao", "data_emissao", 
                       "validade", "situacao", "orgao_emissor", "observacoes"]
        },
        "CNDT": {
            "fields": ["nome", "cpf_cnpj", "numero_certidao", "data_expedicao", 
                       "validade", "situacao", "base_legal", "orgao_emissor", 
                       "url_autenticacao", "informacao_importante", "gratuita"]
        },
        "CNPJ": {
            "fields": ["numero_inscricao", "data_abertura", "nome_empresarial", "nome_fantasia", 
                       "porte", "cnae_principal_codigo", "cnae_principal_descricao", 
                       "cnae_secundarias", "natureza_juridica_codigo", "natureza_juridica_descricao", 
                       "logradouro", "numero", "complemento", "cep", "bairro_distrito", 
                       "municipio", "uf", "endereco_eletronico", "telefone", 
                       "ente_federativo_responsavel", "situacao_cadastral", 
                       "data_situacao_cadastral", "motivo_situacao_cadastral", 
                       "situacao_especial", "data_situacao_especial"]
        },
        "Contrato Social": {
            "fields": ["nome_sociedade", "data_abertura", "objeto_social", 
                       "cotas_total", "valor_cota", "endereco_sede", "municipio", "uf", 
                       "socios", "prazo_duracao", "clausulas_especiais"]
        },
        "Contrato Locação": {
            "fields": ["numero_contrato", "locador_nome", "locatario_nome", "endereco_imovel", 
                       "cidade", "estado", "valor_mensal", "data_inicio", "data_fim", 
                       "prazo_meses", "finalidade", "condicoes_pagamento", "clausulas"]
        },
        "CREMESP": {
            "fields": ["numero_registro", "estabelecimento", "mantenedor", "cnpj", 
                       "endereco", "classificacao", "responsavel_tecnico", "crm_responsavel", 
                       "validade", "data_emissao"]
        },
        "CRF FGTS": {
            "fields": ["inscricao", "razao_social", "endereco", 
                       "cidade", "estado", "numero_certificacao", "data_emissao", 
                       "validade", "situacao"]
        },
        "EXTRATOS BANCARIOS": {
            "fields": ["nome_titular", "cpf_cnpj", "banco", "agencia", "conta", 
                       "tipo_conta", "saldo_atual", "periodo_inicio", "periodo_fim", 
                       "operacao_descricao", "valor_operacao", "tipo_operacao", "data_operacao"]
        },
        "NFTS": {
            "fields": ["numero_nota", "data_emissao", "prestador_nome", "prestador_cnpj", 
                       "tomador_nome", "tomador_cnpj", "descricao_servico", "valor_total", 
                       "aliquota", "codigo_servico", "municipio_emissao", "uf_emissao"]
        }
    }

    # Region Map
    REGION_MAP: Dict[str, str] = {
        "SP": "Sudeste", "RJ": "Sudeste", "MG": "Sudeste", "ES": "Sudeste",
        "PR": "Sul", "SC": "Sul", "RS": "Sul",
        "BA": "Nordeste", "PE": "Nordeste", "CE": "Nordeste",
        "AM": "Norte", "PA": "Norte",
        "DF": "Centro-Oeste", "GO": "Centro-Oeste"
    }

    class Config:
        env_file = ".env"
        env_file_encoding = 'utf-8'

settings = Settings()
