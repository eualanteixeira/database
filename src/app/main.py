import os
import pyodbc
from dotenv import load_dotenv
import psycopg
from abc import ABC, abstractmethod

load_dotenv()

# ============================================================
# Exceptions
# ============================================================

class DatabaseConnectionError(Exception):
    pass


class DatabaseQueryError(Exception):
    pass


# ============================================================
# Classe Base
# ============================================================

class Database(ABC):

    def __init__(self, database, username, password):
        self._database = database
        self._username = username
        self._password = password
        self._connection = None

    @abstractmethod
    def open_connection(self):
        pass

    def close_connection(self):

        if self._connection:
            try:
                self._connection.close()
                self._connection = None
            except Exception as e:
                raise DatabaseConnectionError(
                    f"Erro ao fechar conexão: {e}"
                )

    def __enter__(self):
        self.open_connection()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close_connection()

    def _validate_connection(self):

        if not self._connection:
            raise DatabaseConnectionError(
                "Conexão não estabelecida. Execute open_connection() primeiro."
            )

    # ========================================================
    # SELECT
    # ========================================================

    def execute_query(
        self,
        query,
        params=None,
        fetch='all',
        return_description=False
    ):

        self._validate_connection()

        try:

            with self._connection.cursor() as cursor:
                cursor.execute(query, params or ())

                if fetch == 'one':
                    result = cursor.fetchone()
                elif fetch == 'all':
                    result = cursor.fetchall()
                else:
                    result = None

                if return_description:
                    return result, cursor.description

                return result

        except Exception as e:
            raise DatabaseQueryError(
                f"Erro ao executar consulta: {e}"
            )

    # ========================================================
    # INSERT / UPDATE / DELETE / EXEC
    # ========================================================

    def execute(self, query, params=None):

        self._validate_connection()

        try:

            with self._connection.cursor() as cursor:

                cursor.execute(query, params or ())
                rows_affected = cursor.rowcount
            self._connection.commit()

            return rows_affected

        except Exception as e:

            self._connection.rollback()

            raise DatabaseQueryError(
                f"Erro ao executar comando: {e}"
            )

    # ========================================================
    # INSERT / UPDATE / DELETE EM LOTE
    # ========================================================

    def execute_many(self, query, params_list):

        self._validate_connection()

        if not params_list:
            return 0

        try:

            with self._connection.cursor() as cursor:

                cursor.executemany(query, params_list)

                rows_affected = cursor.rowcount

            self._connection.commit()

            return rows_affected

        except Exception as e:

            self._connection.rollback()

            raise DatabaseQueryError(
                f"Erro ao executar comando em lote: {e}"
            )
    
    # ========================================================
    # PROCEDURE COM RETORNO
    # ========================================================

    def execute_scalar(self, query, params=None):

        self._validate_connection()

        try:

            with self._connection.cursor() as cursor:

                cursor.execute(query, params or ())
                result = cursor.fetchone()
            self._connection.commit()

            return result

        except Exception as e:

            self._connection.rollback()
            raise DatabaseQueryError(
                f"Erro ao executar procedure: {e}"
            )

## Database sql server
class SQLServerDB(Database):

    def __init__(self, driver, server, database, username, password):
        super().__init__(database, username, password)
        self._driver = driver
        self._server = server

    def open_connection(self):

        try:

            connection_string = (
                f"Driver={self._driver};"
                f"Server={self._server};"
                f"Database={self._database};"
                f"UID={self._username};"
                f"PWD={self._password};"
                f"TrustServerCertificate=yes;"
            )

            self._connection = pyodbc.connect(
                connection_string,
                timeout=10
            )

        except Exception as e:

            raise DatabaseConnectionError(
                f"Erro ao conectar ao SQL Server: {e}"
            )
        
#TO DO
# class OracleDB(Database):
    # def __init__(self) -> None:
    #     super().__init__(self, database, username, password)
    #     self._driver = os.getenv('ORACLE_DRIVER')
    #     self._host = os.getenv('ORACLE_HOST')
    #     self._port = os.getenv('ORACLE_PORT')
    #     self._database = os.getenv('ORACLE_DATABASE')
    #     self._username = os.getenv('ORACLE_HOST_NAME')
    #     self._password = os.getenv('ORACLE_PASSWORD')

    # def open_connection(self):
    #     try:
    #         dsn = f"(DESCRIPTION=(ADDRESS=(PROTOCOL=TCP)(HOST={self._host})(PORT={self._port}))(CONNECT_DATA=(SERVICE_NAME={self._database})))"
    #         data = f"DRIVER={self._driver};DBQ={dsn};UID={self._username};PWD={self._password}"
    #         self._connection = db.connect(data)
    #         return self._connection.cursor()
    #     except Exception as e:
    #         raise Exception(f"Erro ao conectar ao Oracle: {str(e)}")
        

class PostgreSQLDB(Database):

    def __init__(self, host, port, database, username, password):
        super().__init__(database, username, password)
        self._host = host
        self._port = port

    def open_connection(self):

        try:

            self._connection = psycopg.connect(
                host=self._host,
                port=self._port,
                dbname=self._database,
                user=self._username,
                password=self._password,
                connect_timeout=10
            )

        except Exception as e:

            raise DatabaseConnectionError(
                f"Erro ao conectar ao PostgreSQL: {e}"
            )
    
if __name__ == '__main__':

    # SQL Server
    driver =  os.getenv('SQLSERVER_DRIVER')
    server = os.getenv('SQLSERVER_HOST')
    database = os.getenv('SQLSERVER_DATABASE')
    username = os.getenv('SQLSERVER_USER_NAME')
    password = os.getenv('SQLSERVER_PASSWORD')
    
    with SQLServerDB(driver=driver, server=server, database=database, username=username, password=password) as db:

        resultado = db.execute_query(
        "SELECT LOGIN, NOME FROM RODOPE WHERE LOGIN = 'ATEIXEIRA'"
    )

    print(resultado)

    # # Para Oracle
    # db_instance_oracle = OracleDB()
    # try:
    #     cursor = db_instance_oracle.open_connection()
    #     print("Conectado ao Oracle com sucesso.")
    # finally:
    #     print(db_instance_oracle.close_connection())

    #PostgreSQL
    host = os.getenv('POSTGRES_HOST')
    porta = os.getenv('POSTGRES_PORT')
    database = os.getenv('POSTGRES_DATABASE')
    username = os.getenv('POSTGRES_USER')
    password = os.getenv('POSTGRES_PASSWORD')

    db_instance_postgres = PostgreSQLDB(host=host, port=porta, database=database, username=username, password=password)

    with PostgreSQLDB(
        host=host,
        port=porta,
        database=database,
        username=username,
        password=password
        ) as db:

        versao = db.execute_query(
        "SELECT version()",
        fetch='one'
    )

    print(versao)
