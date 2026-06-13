"""
Database Connection Manager

Manages SQL Server connections with connection pooling and error handling.
"""

import pyodbc
from typing import Optional, Dict, Any
from contextlib import contextmanager
import os


class DatabaseManager:
    """
    Manages database connections for the query API.

    Uses environment variables for configuration and implements
    connection pooling for better performance.
    """

    def __init__(self):
        self.connection_string = self._build_connection_string()
        self._connection = None

    def _build_connection_string(self) -> str:
        """Build connection string from environment variables"""
        server = os.getenv("DB_SERVER", "localhost")
        database = os.getenv("DB_DATABASE", "GRC_Copilot")
        username = os.getenv("DB_USERNAME", "")
        password = os.getenv("DB_PASSWORD", "")
        driver = os.getenv("DB_DRIVER", "{ODBC Driver 18 for SQL Server}")
        trusted = os.getenv("DB_TRUSTED_CONNECTION", "False").lower() == "true"
        trust_cert = os.getenv("DB_TRUST_SERVER_CERTIFICATE", "True").lower() == "true"
        timeout = os.getenv("DB_CONNECTION_TIMEOUT", "30")

        if trusted:
            conn_str = (
                f"DRIVER={driver};"
                f"SERVER={server};"
                f"DATABASE={database};"
                f"Trusted_Connection=yes;"
                f"TrustServerCertificate={'yes' if trust_cert else 'no'};"
                f"Connection Timeout={timeout};"
            )
        else:
            conn_str = (
                f"DRIVER={driver};"
                f"SERVER={server};"
                f"DATABASE={database};"
                f"UID={username};"
                f"PWD={password};"
                f"TrustServerCertificate={'yes' if trust_cert else 'no'};"
                f"Connection Timeout={timeout};"
            )

        return conn_str

    def get_connection(self):
        """Get database connection"""
        if self._connection is None:
            self._connection = pyodbc.connect(self.connection_string)
        return self._connection

    @contextmanager
    def get_cursor(self):
        """
        Get a database cursor with automatic cleanup.

        Usage:
            with db.get_cursor() as cursor:
                cursor.execute("SELECT ...")
                results = cursor.fetchall()
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            yield cursor
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    def execute_query(self, sql: str, params: Optional[list] = None) -> list:
        """
        Execute a SELECT query and return results as list of dicts.

        Args:
            sql: SQL query string
            params: Query parameters

        Returns:
            List of result dictionaries
        """
        with self.get_cursor() as cursor:
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)

            # Get column names
            columns = [column[0] for column in cursor.description]

            # Fetch results and convert to dicts
            results = []
            for row in cursor.fetchall():
                row_dict = {}
                for i, value in enumerate(row):
                    # Handle special types
                    if value is not None:
                        if hasattr(value, "isoformat"):  # datetime objects
                            row_dict[columns[i]] = value.isoformat()
                        else:
                            row_dict[columns[i]] = value
                    else:
                        row_dict[columns[i]] = None
                results.append(row_dict)

            return results

    def test_connection(self) -> Dict[str, Any]:
        """Test database connection"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute("SELECT @@VERSION as version, DB_NAME() as database")
                row = cursor.fetchone()
                return {
                    "success": True,
                    "database": row.database,
                    "version": row.version.split("\n")[0],  # First line only
                }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def close(self):
        """Close database connection"""
        if self._connection:
            self._connection.close()
            self._connection = None
