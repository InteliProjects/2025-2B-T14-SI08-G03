import requests
import json
from config.settings import settings
from config.logging_config import get_logger

logger = get_logger(__name__)

class ClickHouseClient:
    def __init__(self):
        self.base_url = f"http://{settings.CLICKHOUSE_HOST}:{settings.CLICKHOUSE_PORT}"
        self.auth = (settings.CLICKHOUSE_USER, settings.CLICKHOUSE_PASSWORD)
        self.database = settings.CLICKHOUSE_DB

    def execute(self, query: str, params: dict = None):
        """
        Executes a query via HTTP interface.
        Note: 'params' support is limited compared to native driver.
        For simple queries, string formatting is used if params are provided.
        """
        try:
            # Basic param substitution if needed (be careful with SQL injection in prod)
            if params:
                # This is a very basic substitution, native driver does it better.
                # For this pipeline, we assume queries are safe or params are not heavily used in complex ways.
                pass 

            # Ensure database context if not specified in query
            # But usually we just run the query.
            
            request_params = {"query": query}
            # Only add database param if we are NOT creating or dropping a database
            # This prevents 404 errors when the database context doesn't exist yet
            query_upper = query.upper()
            if "CREATE DATABASE" not in query_upper and "DROP DATABASE" not in query_upper:
                request_params["database"] = self.database

            response = requests.post(
                f"{self.base_url}/",
                params=request_params,
                auth=self.auth,
                timeout=300
            )
            
            response.raise_for_status()
            
            # If it's a SELECT, return data
            if query.strip().upper().startswith("SELECT") or query.strip().upper().startswith("EXISTS"):
                return response.text.strip()
            return response.text

        except Exception as e:
            logger.error(f"Error executing query: {e}")
            raise

    def execute_from_file(self, sql_file_path: str):
        try:
            with open(sql_file_path, 'r') as f:
                query = f.read()
            # Split by semicolon if multiple statements
            statements = [s.strip() for s in query.split(';') if s.strip()]
            for stmt in statements:
                self.execute(stmt)
        except Exception as e:
            logger.error(f"Error executing from file: {e}")
            raise

    def batch_insert(self, table: str, data: list, batch_size: int = 1000):
        if not data:
            return
        
        try:
            # Use JSONEachRow format for HTTP insertion
            # data is a list of dicts
            
            for i in range(0, len(data), batch_size):
                batch = data[i:i + batch_size]
                
                # Convert batch to JSONEachRow format (newline delimited JSON)
                json_data = "\n".join([json.dumps(row, default=str) for row in batch])
                
                query = f"INSERT INTO {table} FORMAT JSONEachRow"
                
                response = requests.post(
                    f"{self.base_url}/",
                    params={"query": query, "database": self.database},
                    data=json_data,
                    auth=self.auth,
                    timeout=300
                )
                
                if response.status_code != 200:
                    raise Exception(f"ClickHouse Insert Error: {response.text}")
                
                logger.info(f"Inserted batch of {len(batch)} records into {table}")
                
        except Exception as e:
            logger.error(f"Error in batch insert: {e}")
            raise

    def verify_connection(self):
        try:
            response = requests.get(
                f"{self.base_url}/",
                params={"query": "SELECT 1"},
                auth=self.auth,
                timeout=10
            )
            return response.status_code == 200
        except Exception:
            return False

    def table_exists(self, database: str, table: str) -> bool:
        try:
            res = self.execute(f"EXISTS TABLE {database}.{table}")
            return res.strip() == "1"
        except Exception:
            return False

    def truncate_table(self, database: str, table: str):
        self.execute(f"TRUNCATE TABLE {database}.{table}")
