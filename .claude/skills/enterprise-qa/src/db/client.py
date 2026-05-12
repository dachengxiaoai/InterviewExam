import sqlite3
from typing import Any


class DBClient:
    def __init__(self, db_path: str):
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row

    def query(self, sql: str, params: tuple[Any, ...] = ()) -> list[dict]:
        rows = self.conn.execute(sql, params).fetchall()
        return [dict(row) for row in rows]
