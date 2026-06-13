"""SQL database tool for querying RAU and control data."""

import sqlite3
from typing import List, Dict, Any


class SQLTool:
    """
    Simple SQL query tool for RAU database access.

    For MVP, this uses SQLite. In production, this would connect
    to enterprise databases (PostgreSQL, Oracle, etc.)
    """

    def __init__(self, db_path=":memory:"):
        """
        Initialize SQL tool.

        Args:
            db_path: Path to SQLite database (default: in-memory)
        """
        self.db_path = db_path
        self.conn = None

    def connect(self):
        """Establish database connection."""
        if not self.conn:
            self.conn = sqlite3.connect(self.db_path)
            self.conn.row_factory = sqlite3.Row  # Return rows as dictionaries

    def disconnect(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
            self.conn = None

    def query(self, sql: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """
        Execute a SQL query and return results.

        Args:
            sql: SQL query string
            params: Query parameters (for prepared statements)

        Returns:
            List of row dictionaries
        """
        self.connect()

        try:
            cursor = self.conn.cursor()
            cursor.execute(sql, params)

            # Convert rows to dictionaries
            columns = (
                [desc[0] for desc in cursor.description] if cursor.description else []
            )
            results = []

            for row in cursor.fetchall():
                results.append(dict(zip(columns, row)))

            return results

        except sqlite3.Error as e:
            print(f"SQL Error: {e}")
            return []

    def execute(self, sql: str, params: tuple = ()) -> int:
        """
        Execute a SQL statement (INSERT, UPDATE, DELETE).

        Args:
            sql: SQL statement
            params: Statement parameters

        Returns:
            Number of affected rows
        """
        self.connect()

        try:
            cursor = self.conn.cursor()
            cursor.execute(sql, params)
            self.conn.commit()
            return cursor.rowcount

        except sqlite3.Error as e:
            print(f"SQL Error: {e}")
            self.conn.rollback()
            return 0

    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()
