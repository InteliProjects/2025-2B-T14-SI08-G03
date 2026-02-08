import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any, Set
from connectors.clickhouse_client import ClickHouseClient
from connectors.minio_client import MinioClient
from config.settings import settings
from config.logging_config import get_logger
from utils.helpers import generate_hash_id, parse_date, safe_decimal, get_region, clean_cnpj

logger = get_logger(__name__)

class GoldLayer:
    def __init__(self):
        self.ch = ClickHouseClient()
        self.minio = MinioClient()
        self.snapshot_date = datetime.now().date()
        self._geo_cache = set()

    def _format_date(self, val):
        d = parse_date(val)
        if d:
            return d.strftime('%Y-%m-%d')
        return None

    def _get_time_fk(self, val):
        d = parse_date(val)
        if d:
            return int(d.strftime('%Y%m%d'))
        return 0

    def _calculate_days_remaining(self, expiry_date):
        """
        Calcula dias restantes até a data de expiração.
        
        Args:
            expiry_date: datetime object ou None
        
        Returns:
            int: Dias restantes (negativo se expirado)
        """
        if not expiry_date:
            return 0
        
        # Garantir que é date, não datetime
        if isinstance(expiry_date, datetime):
            expiry_date = expiry_date.date()
        
        return (expiry_date - self.snapshot_date).days

    def _serialize_field(self, value):
        """
        Serializa campos que podem ser list/dict para string.
        
        Args:
            value: Qualquer tipo de valor
        
        Returns:
            str: String serializada
        """
        if value is None:
            return ''
        
        if isinstance(value, (list, dict)):
            return json.dumps(value, ensure_ascii=False)
        
        return str(value)

    def _validate_required_fields(self, data, required_fields, doc_type):
        """
        Valida se campos obrigatórios existem.
        
        Args:
            data: Dicionário de dados
            required_fields: Lista de campos obrigatórios
            doc_type: Tipo do documento (para logging)
        
        Returns:
            bool: True se válido, False caso contrário
        """
        missing = []
        for field in required_fields:
            if not data.get(field):
                missing.append(field)
        
        if missing:
            logger.warning(f"{doc_type} missing required fields: {missing}")
            return False
        
        return True

    def _safe_batch_insert(self, table, data, table_name):
        """
        Insere dados com tratamento de erros.
        
        Args:
            table: Nome completo da tabela
            data: Lista de dicionários
            table_name: Nome amigável para logging
        """
        if not data:
            logger.info(f"No data to insert into {table_name}")
            return
        
        try:
            self.ch.batch_insert(table, data)
            logger.info(f"Inserted {len(data)} records into {table_name}")
        except Exception as e:
            logger.error(f"Error inserting into {table_name}: {e}", exc_info=True)
            
            # Tentar inserir um por um para identificar o problema
            success = 0
            for i, record in enumerate(data):
                try:
                    self.ch.batch_insert(table, [record])
                    success += 1
                except Exception as inner_e:
                    logger.error(f"Failed to insert record {i} into {table_name}: {inner_e}")
            
            logger.info(f"Partial insert: {success}/{len(data)} successful")

    def _ensure_geography(self, city, state):
        """
        Método helper para inserir geografia sob demanda (upsert).
        Chamado durante processamento de fatos.
        """
        if not city or not state:
            return 1  # Default Geo_PK
        
        city = city.upper().strip()
        state = state.upper().strip()[:2]
        geo_pk = generate_hash_id(f"{state}_{city}", 10**9)
        
        if geo_pk in self._geo_cache:
            return geo_pk
        
        # Verifica se já existe
        query = f"""
            SELECT Geo_PK FROM {settings.CLICKHOUSE_DB}.Dim_Geography 
            WHERE Geo_PK = {geo_pk}
        """
        result = self.ch.execute(query)
        
        if not result:
            # Insere novo
            region = get_region(state)
            geo_row = {
                'Geo_PK': geo_pk,
                'City': city,
                'State_UF': state,
                'State_Full_Name': '',
                'Region': region,
                'Country': 'Brazil'
            }
            self.ch.batch_insert(f"{settings.CLICKHOUSE_DB}.Dim_Geography", [geo_row])
        
        self._geo_cache.add(geo_pk)
        return geo_pk

    def initialize_star_schema(self):
        db = settings.CLICKHOUSE_DB
        
        # Create database first to ensure context exists for drops
        self.ch.execute(f"CREATE DATABASE IF NOT EXISTS {db}")
        
        # Drop tables to ensure clean state
        tables_to_reset = [
            'Dim_Time', 'Dim_Geography', 'Dim_Document_Generic',
            'Dim_NFTS_Service', 'Dim_NFTS_Parties', 'Fact_NFTS', 'Fact_NFTS_Expiry',
            'Dim_Business_FGTS', 'Dim_CRF_FGTS_Metadata', 'Fact_CRF_FGTS', 'Fact_CRF_FGTS_Expiry',
            'Dim_CREMESP_Establishment', 'Dim_CREMESP_Professional', 'Fact_CREMESP', 'Fact_CREMESP_Expiry',
            'Dim_Rental_Parties', 'Dim_Rental_Property', 'Dim_Rental_Terms', 'Fact_Rental_Contract', 'Fact_Rental_Contract_Expiry',
            'Dim_CNDT_Business', 'Dim_CNDT_Metadata', 'Fact_CNDT', 'Fact_CNDT_Expiry',
            'Dim_CND_RFB_Business', 'Dim_CND_RFB_Metadata', 'Fact_CND_RFB', 'Fact_CND_RFB_Expiry',
            'Dim_Company_size', 'Dim_Sector'
        ]
        
        for tb in tables_to_reset:
            self.ch.execute(f"DROP TABLE IF EXISTS {db}.{tb}")

        ddls = [
            f"CREATE DATABASE IF NOT EXISTS {db}",
            
            # Shared Dimensions
            f"""
            CREATE TABLE {db}.Dim_Time (
                Time_PK Int32,
                Full_Date Date,
                Year Int16,
                Quarter Int8,
                Month Int8,
                Month_Name String,
                Day Int8,
                Day_Of_Week Int8,
                Day_Name String,
                Week_Of_Year Int8,
                Is_Weekend UInt8,
                Is_Holiday UInt8
            ) ENGINE = MergeTree() ORDER BY Time_PK
            """,
            f"""
            CREATE TABLE {db}.Dim_Geography (
                Geo_PK Int32,
                City String,
                State_UF String,
                State_Full_Name String,
                Region String,
                Country String DEFAULT 'Brazil'
            ) ENGINE = MergeTree() ORDER BY Geo_PK
            """,
            f"""
            CREATE TABLE {db}.Dim_Document_Generic (
                Doc_Generic_PK Int32,
                Raw_Doc_Type String,
                Source_File_Name String,
                Txt_Path String,
                Processed_At DateTime,
                Fields_Extracted_Count Int16
            ) ENGINE = MergeTree() ORDER BY Doc_Generic_PK
            """,
            f"""
            CREATE TABLE {db}.Dim_Company_size (
                Size_PK Int32,
                Size_Label String,
                Description String
            ) ENGINE = MergeTree() ORDER BY Size_PK
            """,
            f"""
            CREATE TABLE {db}.Dim_Sector (
                Sector_PK Int32,
                Sector_Name String,
                Sector_Code String
            ) ENGINE = MergeTree() ORDER BY Sector_PK
            """,

            # NFTS
            f"""
            CREATE TABLE {db}.Dim_NFTS_Service (
                Service_PK Int32,
                Service_Code String,
                Service_Description String,
                Tax_Rate Decimal(10, 4),
                Total_Amount Decimal(15, 2)
            ) ENGINE = MergeTree() ORDER BY Service_PK
            """,
            f"""
            CREATE TABLE {db}.Dim_NFTS_Parties (
                NFTS_Party_PK Int32,
                Provider_Name String,
                Provider_TaxID String,
                Client_Name String,
                Client_TaxID String
            ) ENGINE = MergeTree() ORDER BY NFTS_Party_PK
            """,
            f"""
            CREATE TABLE {db}.Fact_NFTS (
                NFTS_Fact_PK Int64,
                NFTS_Document_ID String,
                Service_FK Int32,
                Party_FK Int32,
                Issue_Time_FK Int32,
                Due_Time_FK Int32,
                Geo_FK Int32,
                Doc_Generic_FK Int32,
                Days_Remaining_Validity Int32,
                Snapshot_Date Date DEFAULT today()
            ) ENGINE = MergeTree() ORDER BY (NFTS_Fact_PK, Snapshot_Date)
            """,

            # CRF FGTS
            f"""
            CREATE TABLE {db}.Dim_Business_FGTS (
                Business_FGTS_PK Int32,
                CNPJ String,
                Business_Name String,
                Address_Raw String
            ) ENGINE = MergeTree() ORDER BY Business_FGTS_PK
            """,
            f"""
            CREATE TABLE {db}.Dim_CRF_FGTS_Metadata (
                CRF_Metadata_PK Int32,
                Certificate_Number String,
                Status String,
                Validity_Raw String
            ) ENGINE = MergeTree() ORDER BY CRF_Metadata_PK
            """,
            f"""
            CREATE TABLE {db}.Fact_CRF_FGTS (
                CRF_FGTS_Fact_PK Int64,
                Business_FK Int32,
                Issue_Time_FK Int32,
                Expiry_Time_FK Int32,
                Geo_FK Int32,
                Certificate_Metadata_FK Int32,
                Doc_Generic_FK Int32,
                Days_Remaining_Validity Int32,
                Snapshot_Date Date DEFAULT today()
            ) ENGINE = MergeTree() ORDER BY (CRF_FGTS_Fact_PK, Snapshot_Date)
            """,

            # CREMESP
            f"""
            CREATE TABLE {db}.Dim_CREMESP_Establishment (
                Establishment_PK Int32,
                Establishment_Name String,
                Maintainer_Name String,
                CNPJ String,
                Address_Raw String,
                Activity_Classification String
            ) ENGINE = MergeTree() ORDER BY Establishment_PK
            """,
            f"""
            CREATE TABLE {db}.Dim_CREMESP_Professional (
                Professional_PK Int32,
                Responsible_Name String,
                CRM_Number String
            ) ENGINE = MergeTree() ORDER BY Professional_PK
            """,
            f"""
            CREATE TABLE {db}.Fact_CREMESP (
                CREMESP_Fact_PK Int64,
                Establishment_FK Int32,
                Professional_FK Int32,
                Issue_Time_FK Int32,
                Expiry_Time_FK Int32,
                Geo_FK Int32,
                Doc_Generic_FK Int32,
                Days_Remaining_Validity Int32,
                Snapshot_Date Date DEFAULT today()
            ) ENGINE = MergeTree() ORDER BY (CREMESP_Fact_PK, Snapshot_Date)
            """,

            # Rental
            f"""
            CREATE TABLE {db}.Dim_Rental_Parties (
                Rental_Parties_PK Int32,
                Landlord_Name String,
                Tenant_Name String
            ) ENGINE = MergeTree() ORDER BY Rental_Parties_PK
            """,
            f"""
            CREATE TABLE {db}.Dim_Rental_Property (
                Property_PK Int32,
                Property_Address String,
                City String,
                State String
            ) ENGINE = MergeTree() ORDER BY Property_PK
            """,
            f"""
            CREATE TABLE {db}.Dim_Rental_Terms (
                Rental_Terms_PK Int32,
                Monthly_Amount Decimal(15, 2),
                Duration_Months Int16,
                Purpose String,
                Payment_Conditions String,
                Clauses_List String
            ) ENGINE = MergeTree() ORDER BY Rental_Terms_PK
            """,
            f"""
            CREATE TABLE {db}.Fact_Rental_Contract (
                Rental_Fact_PK Int64,
                Rental_Parties_FK Int32,
                Property_FK Int32,
                Contract_Terms_FK Int32,
                Start_Time_FK Int32,
                End_Time_FK Int32,
                Geo_FK Int32,
                Doc_Generic_FK Int32,
                Days_Remaining_Validity Int32,
                Snapshot_Date Date DEFAULT today()
            ) ENGINE = MergeTree() ORDER BY (Rental_Fact_PK, Snapshot_Date)
            """,

            # CNDT
            f"""
            CREATE TABLE {db}.Dim_CNDT_Business (
                CNDT_Business_PK Int32,
                Company_Name String,
                Tax_ID String
            ) ENGINE = MergeTree() ORDER BY CNDT_Business_PK
            """,
            f"""
            CREATE TABLE {db}.Dim_CNDT_Metadata (
                CNDT_Metadata_PK Int32,
                Certificate_Number String,
                Status String,
                Issuing_Body String,
                Legal_Base String,
                Authentication_URL String,
                Is_Free UInt8
            ) ENGINE = MergeTree() ORDER BY CNDT_Metadata_PK
            """,
            f"""
            CREATE TABLE {db}.Fact_CNDT (
                CNDT_Fact_PK Int64,
                CNDT_Business_FK Int32,
                CNDT_Metadata_FK Int32,
                Issue_Time_FK Int32,
                Expiry_Time_FK Int32,
                Doc_Generic_FK Int32,
                Days_Remaining_Validity Int32,
                Snapshot_Date Date DEFAULT today()
            ) ENGINE = MergeTree() ORDER BY (CNDT_Fact_PK, Snapshot_Date)
            """,

            # CND RFB
            f"""
            CREATE TABLE {db}.Dim_CND_RFB_Business (
                CND_RFB_Business_PK Int32,
                CNPJ String,
                Business_Name String
            ) ENGINE = MergeTree() ORDER BY CND_RFB_Business_PK
            """,
            f"""
            CREATE TABLE {db}.Dim_CND_RFB_Metadata (
                CND_Metadata_PK Int32,
                Certificate_Number String,
                Certificate_Type String,
                Status String,
                Issuing_Body String,
                Observations String
            ) ENGINE = MergeTree() ORDER BY CND_Metadata_PK
            """,
            f"""
            CREATE TABLE {db}.Fact_CND_RFB (
                CND_RFB_Fact_PK Int64,
                CND_RFB_Business_FK Int32,
                CND_RFB_Metadata_FK Int32,
                Issue_Time_FK Int32,
                Expiry_Time_FK Int32,
                Doc_Generic_FK Int32,
                Days_Remaining_Validity Int32,
                Snapshot_Date Date DEFAULT today()
            ) ENGINE = MergeTree() ORDER BY (CND_RFB_Fact_PK, Snapshot_Date)
            """
        ]
        
        for ddl in ddls:
            self.ch.execute(ddl)
            
        return {"status": "schema_initialized"}

    def _populate_dim_time(self):
        start_date = datetime(2020, 1, 1).date()
        end_date = datetime(2030, 12, 31).date()
        delta = end_date - start_date
        
        time_rows = []
        day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        month_names = ['', 'January', 'February', 'March', 'April', 'May', 'June', 
                       'July', 'August', 'September', 'October', 'November', 'December']
        
        for i in range(delta.days + 1):
            d = start_date + timedelta(days=i)
            time_pk = int(d.strftime('%Y%m%d'))
            year = d.year
            quarter = (d.month - 1) // 3 + 1
            month = d.month
            month_name = month_names[month]
            day = d.day
            day_of_week = d.weekday()
            day_name = day_names[day_of_week]
            week_of_year = d.isocalendar()[1]
            is_weekend = 1 if day_of_week >= 5 else 0
            is_holiday = 0
            
            time_rows.append({
                'Time_PK': time_pk, 'Full_Date': d.strftime('%Y-%m-%d'), 'Year': year, 'Quarter': quarter,
                'Month': month, 'Month_Name': month_name, 'Day': day, 'Day_Of_Week': day_of_week,
                'Day_Name': day_name, 'Week_Of_Year': week_of_year, 'Is_Weekend': is_weekend, 'Is_Holiday': is_holiday
            })
            
        self.ch.batch_insert(f"{settings.CLICKHOUSE_DB}.Dim_Time", time_rows)

    def _populate_dim_document_generic(self):
        # Escaneia apenas nomes de pastas, não conteúdo
        # Using recursive=False to list top level folders/files
        objects = self.minio.list_objects(settings.BUCKET_SILVER, recursive=False)
        doc_types = set()
        
        for obj in objects:
            if obj.is_dir:
                doc_types.add(obj.object_name.strip('/'))
        
        doc_rows = []
        for doc_type in doc_types:
            doc_pk = generate_hash_id(doc_type, 10**9)
            doc_rows.append({
                'Doc_Generic_PK': doc_pk,
                'Raw_Doc_Type': doc_type,
                'Source_File_Name': f"extracted_{doc_type}",
                'Txt_Path': f"/data/{doc_type}",
                'Processed_At': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'Fields_Extracted_Count': 0
            })
        
        if doc_rows:
            self.ch.batch_insert(f"{settings.CLICKHOUSE_DB}.Dim_Document_Generic", doc_rows)

    def build_shared_dimensions(self):
        # 1. Dim_Time
        self._populate_dim_time()
        
        # 2. Dim_Geography - Apenas registro default
        geo_default = [{
            'Geo_PK': 1, 
            'City': 'Unknown', 
            'State_UF': 'XX', 
            'State_Full_Name': 'Unknown', 
            'Region': 'Desconhecida', 
            'Country': 'Brazil'
        }]
        self.ch.batch_insert(f"{settings.CLICKHOUSE_DB}.Dim_Geography", geo_default)
        
        # 3. Dim_Document_Generic - Baseado em estrutura de pastas
        self._populate_dim_document_generic()
        
        # 4. Dim_Company_size & Dim_Sector (Defaults)
        self.ch.batch_insert(f"{settings.CLICKHOUSE_DB}.Dim_Company_size", [
            {'Size_PK': 1, 'Size_Label': 'Unknown', 'Description': 'Tamanho desconhecido'}
        ])
        self.ch.batch_insert(f"{settings.CLICKHOUSE_DB}.Dim_Sector", [
            {'Sector_PK': 1, 'Sector_Name': 'Unknown', 'Sector_Code': '000'}
        ])
        
        return {"dims_loaded": True}

    def _process_files(self, doc_type_prefix, process_func):
        """
        Processa arquivos de um tipo específico de documento.
        """
        # Using prefix to filter at source if possible, but MinioClient wrapper might not expose it directly in a way we expect
        # But based on standard minio client, prefix is supported.
        objects = self.minio.list_objects(settings.BUCKET_SILVER, prefix=doc_type_prefix, recursive=True)
        results = []
        
        for obj in objects:
            if not obj.object_name.endswith('.json'):
                continue
            
            # Double check prefix just in case
            if not obj.object_name.startswith(doc_type_prefix):
                continue
                
            local_path = f"temp_fact_{obj.object_name.replace('/', '_')}"
            try:
                self.minio.download_file(settings.BUCKET_SILVER, obj.object_name, local_path)
                with open(local_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Add label/doc_type if missing
                if 'label' not in data:
                    data['label'] = doc_type_prefix.strip('/')
                
                res = process_func(data, obj.object_name)
                if res:
                    results.append(res)
            except Exception as e:
                logger.error(f"Error processing {obj.object_name}: {e}", exc_info=True)
            finally:
                if os.path.exists(local_path):
                    os.remove(local_path)
        return results

    def load_fact_nfts(self):
        def process(data, obj_name):
            # VALIDAÇÃO
            required = ['numero_nota', 'data_emissao', 'codigo_servico', 'prestador_cnpj', 'tomador_cnpj']
            if not self._validate_required_fields(data, required, 'NFTS'):
                return None
            
            issue_date = parse_date(data.get('data_emissao'))
            if not issue_date:
                logger.warning(f"Invalid issue_date in {obj_name}")
                return None
            
            due_date = issue_date + timedelta(days=30)
            
            service_fk = generate_hash_id(data.get('codigo_servico'), 10**9)
            party_fk = generate_hash_id(f"{data.get('prestador_cnpj')}_{data.get('tomador_cnpj')}", 10**9)
            
            city = data.get('municipio_emissao')
            state = data.get('uf_emissao')
            geo_fk = self._ensure_geography(city, state)
            
            doc_generic_fk = generate_hash_id(data.get('label', 'NFTS'), 10**9)
            fact_pk = generate_hash_id(data.get('numero_nota'), 10**15)
            
            issue_time_fk = int(issue_date.strftime('%Y%m%d'))
            due_time_fk = int(due_date.strftime('%Y%m%d'))
            
            days_remaining = self._calculate_days_remaining(due_date)
            
            return {
                'fact': {
                    'NFTS_Fact_PK': fact_pk,
                    'NFTS_Document_ID': str(data.get('numero_nota')),
                    'Service_FK': service_fk,
                    'Party_FK': party_fk,
                    'Issue_Time_FK': issue_time_fk,
                    'Due_Time_FK': due_time_fk,
                    'Geo_FK': geo_fk,
                    'Doc_Generic_FK': doc_generic_fk,
                    'Days_Remaining_Validity': days_remaining,
                    'Snapshot_Date': self.snapshot_date.strftime('%Y-%m-%d')
                },
                'dim_service': {
                    'Service_PK': service_fk,
                    'Service_Code': str(data.get('codigo_servico') or ''),
                    'Service_Description': str(data.get('descricao_servico') or ''),
                    'Tax_Rate': safe_decimal(data.get('aliquota')),
                    'Total_Amount': safe_decimal(data.get('valor_total'))
                },
                'dim_party': {
                    'NFTS_Party_PK': party_fk,
                    'Provider_Name': str(data.get('prestador_nome') or ''),
                    'Provider_TaxID': clean_cnpj(data.get('prestador_cnpj')),
                    'Client_Name': str(data.get('tomador_nome') or ''),
                    'Client_TaxID': clean_cnpj(data.get('tomador_cnpj'))
                }
            }

        results = self._process_files("NFTS/", process)
        
        if not results:
            logger.warning("No NFTS records to load")
            return {"nfts_loaded": 0}
            
        unique_services = {}
        unique_parties = {}
        facts = []
        
        for r in results:
            unique_services[r['dim_service']['Service_PK']] = r['dim_service']
            unique_parties[r['dim_party']['NFTS_Party_PK']] = r['dim_party']
            facts.append(r['fact'])
            
        db = settings.CLICKHOUSE_DB
        self.ch.execute(f"TRUNCATE TABLE {db}.Dim_NFTS_Service")
        self.ch.execute(f"TRUNCATE TABLE {db}.Dim_NFTS_Parties")
        self.ch.execute(f"TRUNCATE TABLE {db}.Fact_NFTS")
        
        self._safe_batch_insert(f"{db}.Dim_NFTS_Service", list(unique_services.values()), "Dim_NFTS_Service")
        self._safe_batch_insert(f"{db}.Dim_NFTS_Parties", list(unique_parties.values()), "Dim_NFTS_Parties")
        self._safe_batch_insert(f"{db}.Fact_NFTS", facts, "Fact_NFTS")
            
        return {"nfts_loaded": len(facts)}

    def load_fact_crf_fgts(self):
        def process(data, obj_name):
            required = ['numero_certificacao', 'inscricao', 'data_emissao']
            if not self._validate_required_fields(data, required, 'CRF_FGTS'):
                return None

            business_fk = generate_hash_id(data.get('inscricao'), 10**9)
            metadata_fk = generate_hash_id(data.get('numero_certificacao'), 10**9)
            
            issue_date = parse_date(data.get('data_emissao'))
            expiry_date = parse_date(data.get('validade'))
            
            issue_time_fk = int(issue_date.strftime('%Y%m%d')) if issue_date else 0
            expiry_time_fk = int(expiry_date.strftime('%Y%m%d')) if expiry_date else 0
            
            city = data.get('cidade')
            state = data.get('estado')
            geo_fk = self._ensure_geography(city, state)
            
            doc_generic_fk = generate_hash_id(data.get('label', 'CRF FGTS'), 10**9)
            days_remaining = self._calculate_days_remaining(expiry_date)
            fact_pk = generate_hash_id(data.get('numero_certificacao'), 10**15)
            
            return {
                'fact': {
                    'CRF_FGTS_Fact_PK': fact_pk,
                    'Business_FK': business_fk,
                    'Issue_Time_FK': issue_time_fk,
                    'Expiry_Time_FK': expiry_time_fk,
                    'Geo_FK': geo_fk,
                    'Certificate_Metadata_FK': metadata_fk,
                    'Doc_Generic_FK': doc_generic_fk,
                    'Days_Remaining_Validity': days_remaining,
                    'Snapshot_Date': self.snapshot_date.strftime('%Y-%m-%d')
                },
                'dim_business': {
                    'Business_FGTS_PK': business_fk,
                    'CNPJ': clean_cnpj(data.get('inscricao')),
                    'Business_Name': str(data.get('razao_social') or ''),
                    'Address_Raw': str(data.get('endereco') or '')
                },
                'dim_metadata': {
                    'CRF_Metadata_PK': metadata_fk,
                    'Certificate_Number': str(data.get('numero_certificacao') or ''),
                    'Status': str(data.get('situacao') or ''),
                    'Validity_Raw': str(data.get('validade') or '')
                }
            }

        results = self._process_files("CRF FGTS/", process)
        
        if not results:
            return {"crf_fgts_loaded": 0}

        unique_business = {}
        unique_metadata = {}
        facts = []
        
        for r in results:
            unique_business[r['dim_business']['Business_FGTS_PK']] = r['dim_business']
            unique_metadata[r['dim_metadata']['CRF_Metadata_PK']] = r['dim_metadata']
            facts.append(r['fact'])

        db = settings.CLICKHOUSE_DB
        self.ch.execute(f"TRUNCATE TABLE {db}.Dim_Business_FGTS")
        self.ch.execute(f"TRUNCATE TABLE {db}.Dim_CRF_FGTS_Metadata")
        self.ch.execute(f"TRUNCATE TABLE {db}.Fact_CRF_FGTS")

        self._safe_batch_insert(f"{db}.Dim_Business_FGTS", list(unique_business.values()), "Dim_Business_FGTS")
        self._safe_batch_insert(f"{db}.Dim_CRF_FGTS_Metadata", list(unique_metadata.values()), "Dim_CRF_FGTS_Metadata")
        self._safe_batch_insert(f"{db}.Fact_CRF_FGTS", facts, "Fact_CRF_FGTS")
            
        return {"crf_fgts_loaded": len(facts)}

    def load_fact_cremesp(self):
        def process(data, obj_name):
            required = ['cnpj', 'crm_responsavel', 'data_emissao']
            if not self._validate_required_fields(data, required, 'CREMESP'):
                return None

            est_fk = generate_hash_id(data.get('cnpj'), 10**9)
            prof_fk = generate_hash_id(data.get('crm_responsavel'), 10**9)
            
            issue_date = parse_date(data.get('data_emissao'))
            expiry_date = parse_date(data.get('validade'))
            
            issue_time_fk = int(issue_date.strftime('%Y%m%d')) if issue_date else 0
            expiry_time_fk = int(expiry_date.strftime('%Y%m%d')) if expiry_date else 0
            
            # CREMESP doesn't have clear city/state fields in the example, usually in address
            # We'll try to parse or leave as default
            # Assuming address is raw string
            geo_fk = 1 # Default
            
            doc_generic_fk = generate_hash_id(data.get('label', 'CREMESP'), 10**9)
            days_remaining = self._calculate_days_remaining(expiry_date)
            
            # Fix for missing numero_registro
            unique_key = f"{data.get('cnpj')}_{data.get('crm_responsavel')}"
            numero_registro = data.get('numero_registro') or data.get('numero_licenca') or unique_key
            fact_pk = generate_hash_id(numero_registro, 10**15)
            
            return {
                'fact': {
                    'CREMESP_Fact_PK': fact_pk,
                    'Establishment_FK': est_fk,
                    'Professional_FK': prof_fk,
                    'Issue_Time_FK': issue_time_fk,
                    'Expiry_Time_FK': expiry_time_fk,
                    'Geo_FK': geo_fk,
                    'Doc_Generic_FK': doc_generic_fk,
                    'Days_Remaining_Validity': days_remaining,
                    'Snapshot_Date': self.snapshot_date.strftime('%Y-%m-%d')
                },
                'dim_est': {
                    'Establishment_PK': est_fk,
                    'Establishment_Name': str(data.get('estabelecimento') or ''),
                    'Maintainer_Name': str(data.get('mantenedor') or ''),
                    'CNPJ': clean_cnpj(data.get('cnpj')),
                    'Address_Raw': str(data.get('endereco') or ''),
                    'Activity_Classification': str(data.get('classificacao') or '')
                },
                'dim_prof': {
                    'Professional_PK': prof_fk,
                    'Responsible_Name': str(data.get('responsavel_tecnico') or ''),
                    'CRM_Number': str(data.get('crm_responsavel') or '')
                }
            }

        results = self._process_files("CREMESP/", process)
        
        if not results:
            return {"cremesp_loaded": 0}

        unique_est = {}
        unique_prof = {}
        facts = []
        
        for r in results:
            unique_est[r['dim_est']['Establishment_PK']] = r['dim_est']
            unique_prof[r['dim_prof']['Professional_PK']] = r['dim_prof']
            facts.append(r['fact'])

        db = settings.CLICKHOUSE_DB
        self.ch.execute(f"TRUNCATE TABLE {db}.Dim_CREMESP_Establishment")
        self.ch.execute(f"TRUNCATE TABLE {db}.Dim_CREMESP_Professional")
        self.ch.execute(f"TRUNCATE TABLE {db}.Fact_CREMESP")

        self._safe_batch_insert(f"{db}.Dim_CREMESP_Establishment", list(unique_est.values()), "Dim_CREMESP_Establishment")
        self._safe_batch_insert(f"{db}.Dim_CREMESP_Professional", list(unique_prof.values()), "Dim_CREMESP_Professional")
        self._safe_batch_insert(f"{db}.Fact_CREMESP", facts, "Fact_CREMESP")
            
        return {"cremesp_loaded": len(facts)}

    def load_fact_rental(self):
        def process(data, obj_name):
            # Relaxed requirements: numero_contrato might be null
            required = ['data_inicio', 'data_fim']
            if not self._validate_required_fields(data, required, 'RENTAL'):
                return None

            parties_fk = generate_hash_id(f"{data.get('locador_nome')}_{data.get('locatario_nome')}", 10**9)
            prop_fk = generate_hash_id(data.get('endereco_imovel'), 10**9)
            
            # Handle missing numero_contrato
            contract_num = data.get('numero_contrato')
            if not contract_num:
                # Generate a surrogate key based on other fields
                contract_num = f"UNK_{parties_fk}_{data.get('data_inicio')}"
            
            terms_fk = generate_hash_id(contract_num, 10**9)
            
            start_date = parse_date(data.get('data_inicio'))
            end_date = parse_date(data.get('data_fim'))
            
            start_time_fk = int(start_date.strftime('%Y%m%d')) if start_date else 0
            end_time_fk = int(end_date.strftime('%Y%m%d')) if end_date else 0
            
            city = data.get('cidade')
            state = data.get('estado')
            geo_fk = self._ensure_geography(city, state)
            
            doc_generic_fk = generate_hash_id(data.get('label', 'Contrato Locação'), 10**9)
            days_remaining = self._calculate_days_remaining(end_date)
            fact_pk = generate_hash_id(contract_num, 10**15)
            
            clausulas = self._serialize_field(data.get('clausulas'))
            
            return {
                'fact': {
                    'Rental_Fact_PK': fact_pk,
                    'Rental_Parties_FK': parties_fk,
                    'Property_FK': prop_fk,
                    'Contract_Terms_FK': terms_fk,
                    'Start_Time_FK': start_time_fk,
                    'End_Time_FK': end_time_fk,
                    'Geo_FK': geo_fk,
                    'Doc_Generic_FK': doc_generic_fk,
                    'Days_Remaining_Validity': days_remaining,
                    'Snapshot_Date': self.snapshot_date.strftime('%Y-%m-%d')
                },
                'dim_parties': {
                    'Rental_Parties_PK': parties_fk,
                    'Landlord_Name': str(data.get('locador_nome') or ''),
                    'Tenant_Name': str(data.get('locatario_nome') or '')
                },
                'dim_prop': {
                    'Property_PK': prop_fk,
                    'Property_Address': str(data.get('endereco_imovel') or ''),
                    'City': str(data.get('cidade') or ''),
                    'State': str(data.get('estado') or '')
                },
                'dim_terms': {
                    'Rental_Terms_PK': terms_fk,
                    'Monthly_Amount': safe_decimal(data.get('valor_mensal')),
                    'Duration_Months': int(safe_decimal(data.get('prazo_meses'))),
                    'Purpose': str(data.get('finalidade') or ''),
                    'Payment_Conditions': str(data.get('condicoes_pagamento') or ''),
                    'Clauses_List': clausulas
                }
            }

        results = self._process_files("Contrato Locação/", process)
        
        if not results:
            return {"rental_loaded": 0}

        unique_parties = {}
        unique_prop = {}
        unique_terms = {}
        facts = []
        
        for r in results:
            unique_parties[r['dim_parties']['Rental_Parties_PK']] = r['dim_parties']
            unique_prop[r['dim_prop']['Property_PK']] = r['dim_prop']
            unique_terms[r['dim_terms']['Rental_Terms_PK']] = r['dim_terms']
            facts.append(r['fact'])

        db = settings.CLICKHOUSE_DB
        self.ch.execute(f"TRUNCATE TABLE {db}.Dim_Rental_Parties")
        self.ch.execute(f"TRUNCATE TABLE {db}.Dim_Rental_Property")
        self.ch.execute(f"TRUNCATE TABLE {db}.Dim_Rental_Terms")
        self.ch.execute(f"TRUNCATE TABLE {db}.Fact_Rental_Contract")

        self._safe_batch_insert(f"{db}.Dim_Rental_Parties", list(unique_parties.values()), "Dim_Rental_Parties")
        self._safe_batch_insert(f"{db}.Dim_Rental_Property", list(unique_prop.values()), "Dim_Rental_Property")
        self._safe_batch_insert(f"{db}.Dim_Rental_Terms", list(unique_terms.values()), "Dim_Rental_Terms")
        self._safe_batch_insert(f"{db}.Fact_Rental_Contract", facts, "Fact_Rental_Contract")
            
        return {"rental_loaded": len(facts)}

    def load_fact_cndt(self):
        def process(data, obj_name):
            required = ['numero_certidao', 'cpf_cnpj', 'data_expedicao']
            if not self._validate_required_fields(data, required, 'CNDT'):
                return None

            business_fk = generate_hash_id(data.get('cpf_cnpj'), 10**9)
            metadata_fk = generate_hash_id(data.get('numero_certidao'), 10**9)
            
            issue_date = parse_date(data.get('data_expedicao'))
            expiry_date = parse_date(data.get('validade'))
            
            issue_time_fk = int(issue_date.strftime('%Y%m%d')) if issue_date else 0
            expiry_time_fk = int(expiry_date.strftime('%Y%m%d')) if expiry_date else 0
            
            doc_generic_fk = generate_hash_id(data.get('label', 'CNDT'), 10**9)
            days_remaining = self._calculate_days_remaining(expiry_date)
            fact_pk = generate_hash_id(data.get('numero_certidao'), 10**15)
            
            is_free = 1 if str(data.get('gratuita')).lower() in ('sim', 'true', '1') else 0
            
            # Fix typo in url_autenticacao
            url_auth = (
                data.get('url_autenticacao') or 
                data.get('url_autentiocacao') or 
                ''
            )

            return {
                'fact': {
                    'CNDT_Fact_PK': fact_pk,
                    'CNDT_Business_FK': business_fk,
                    'CNDT_Metadata_FK': metadata_fk,
                    'Issue_Time_FK': issue_time_fk,
                    'Expiry_Time_FK': expiry_time_fk,
                    'Doc_Generic_FK': doc_generic_fk,
                    'Days_Remaining_Validity': days_remaining,
                    'Snapshot_Date': self.snapshot_date.strftime('%Y-%m-%d')
                },
                'dim_business': {
                    'CNDT_Business_PK': business_fk,
                    'Company_Name': str(data.get('nome') or ''),
                    'Tax_ID': clean_cnpj(data.get('cpf_cnpj'))
                },
                'dim_metadata': {
                    'CNDT_Metadata_PK': metadata_fk,
                    'Certificate_Number': str(data.get('numero_certidao') or ''),
                    'Status': str(data.get('situacao') or ''),
                    'Issuing_Body': str(data.get('orgao_emissor') or ''),
                    'Legal_Base': str(data.get('base_legal') or ''),
                    'Authentication_URL': str(url_auth),
                    'Is_Free': is_free
                }
            }

        results = self._process_files("CNDT/", process)
        
        if not results:
            return {"cndt_loaded": 0}

        unique_business = {}
        unique_metadata = {}
        facts = []
        
        for r in results:
            unique_business[r['dim_business']['CNDT_Business_PK']] = r['dim_business']
            unique_metadata[r['dim_metadata']['CNDT_Metadata_PK']] = r['dim_metadata']
            facts.append(r['fact'])

        db = settings.CLICKHOUSE_DB
        self.ch.execute(f"TRUNCATE TABLE {db}.Dim_CNDT_Business")
        self.ch.execute(f"TRUNCATE TABLE {db}.Dim_CNDT_Metadata")
        self.ch.execute(f"TRUNCATE TABLE {db}.Fact_CNDT")

        self._safe_batch_insert(f"{db}.Dim_CNDT_Business", list(unique_business.values()), "Dim_CNDT_Business")
        self._safe_batch_insert(f"{db}.Dim_CNDT_Metadata", list(unique_metadata.values()), "Dim_CNDT_Metadata")
        self._safe_batch_insert(f"{db}.Fact_CNDT", facts, "Fact_CNDT")
            
        return {"cndt_loaded": len(facts)}

    def load_fact_cnd_rfb(self):
        def process(data, obj_name):
            required = ['numero_certidao', 'cnpj', 'data_emissao']
            if not self._validate_required_fields(data, required, 'CND RFB'):
                return None

            business_fk = generate_hash_id(data.get('cnpj'), 10**9)
            metadata_fk = generate_hash_id(data.get('numero_certidao'), 10**9)
            
            issue_date = parse_date(data.get('data_emissao'))
            expiry_date = parse_date(data.get('validade'))
            
            issue_time_fk = int(issue_date.strftime('%Y%m%d')) if issue_date else 0
            expiry_time_fk = int(expiry_date.strftime('%Y%m%d')) if expiry_date else 0
            
            doc_generic_fk = generate_hash_id(data.get('label', 'CND RFB'), 10**9)
            days_remaining = self._calculate_days_remaining(expiry_date)
            fact_pk = generate_hash_id(data.get('numero_certidao'), 10**15)
            
            obs = self._serialize_field(data.get('observacoes'))
            
            return {
                'fact': {
                    'CND_RFB_Fact_PK': fact_pk,
                    'CND_RFB_Business_FK': business_fk,
                    'CND_RFB_Metadata_FK': metadata_fk,
                    'Issue_Time_FK': issue_time_fk,
                    'Expiry_Time_FK': expiry_time_fk,
                    'Doc_Generic_FK': doc_generic_fk,
                    'Days_Remaining_Validity': days_remaining,
                    'Snapshot_Date': self.snapshot_date.strftime('%Y-%m-%d')
                },
                'dim_business': {
                    'CND_RFB_Business_PK': business_fk,
                    'CNPJ': clean_cnpj(data.get('cnpj')),
                    'Business_Name': '' # Not in JSON
                },
                'dim_metadata': {
                    'CND_Metadata_PK': metadata_fk,
                    'Certificate_Number': str(data.get('numero_certidao') or ''),
                    'Certificate_Type': str(data.get('tipo_certidao') or ''),
                    'Status': str(data.get('situacao') or ''),
                    'Issuing_Body': str(data.get('orgao_emissor') or ''),
                    'Observations': obs
                }
            }

        results = self._process_files("CND RFB/", process)
        
        if not results:
            return {"cnd_rfb_loaded": 0}

        unique_business = {}
        unique_metadata = {}
        facts = []
        
        for r in results:
            unique_business[r['dim_business']['CND_RFB_Business_PK']] = r['dim_business']
            unique_metadata[r['dim_metadata']['CND_Metadata_PK']] = r['dim_metadata']
            facts.append(r['fact'])

        db = settings.CLICKHOUSE_DB
        self.ch.execute(f"TRUNCATE TABLE {db}.Dim_CND_RFB_Business")
        self.ch.execute(f"TRUNCATE TABLE {db}.Dim_CND_RFB_Metadata")
        self.ch.execute(f"TRUNCATE TABLE {db}.Fact_CND_RFB")

        self._safe_batch_insert(f"{db}.Dim_CND_RFB_Business", list(unique_business.values()), "Dim_CND_RFB_Business")
        self._safe_batch_insert(f"{db}.Dim_CND_RFB_Metadata", list(unique_metadata.values()), "Dim_CND_RFB_Metadata")
        self._safe_batch_insert(f"{db}.Fact_CND_RFB", facts, "Fact_CND_RFB")
            
        return {"cnd_rfb_loaded": len(facts)}

# Airflow Callables
def run_gold_init_schema(**context):
    layer = GoldLayer()
    return layer.initialize_star_schema()

def run_gold_dimensions(**context):
    layer = GoldLayer()
    return layer.build_shared_dimensions()

def run_gold_fact_nfts(**context):
    layer = GoldLayer()
    return layer.load_fact_nfts()

def run_gold_fact_crf_fgts(**context):
    layer = GoldLayer()
    return layer.load_fact_crf_fgts()

def run_gold_fact_cremesp(**context):
    layer = GoldLayer()
    return layer.load_fact_cremesp()

def run_gold_fact_rental(**context):
    layer = GoldLayer()
    return layer.load_fact_rental()

def run_gold_fact_cndt(**context):
    layer = GoldLayer()
    return layer.load_fact_cndt()

def run_gold_fact_cnd_rfb(**context):
    layer = GoldLayer()
    return layer.load_fact_cnd_rfb()
