from typing import Any, List, Tuple
from db.SqliteBase import SqliteBase


class SqliteMgr( SqliteBase ):
        def __init__(self, dbFile):
                super().__init__(dbFile)

        #
        def createTable(self, tableName: str, columns: str):
                query = f"CREATE TABLE IF NOT EXISTS {tableName} ({columns})"
                return super().execute(query)

        #
        def insert(self, tableName: str, columns: str, values: Tuple[Any, ...]):
                placeholders = ', '.join(['?' for _ in values])
                query = f"INSERT INTO {tableName} ({columns}) VALUES ({placeholders})"
                return super().execute(query, values)

        #
        def fetchAll(self, tableName: str) -> List[Tuple]:
                query = f"SELECT * FROM {tableName}"
                return super().fetchAll(query)

        #       
        def fetchByCondition(self, tableName: str, condition: str, values: Tuple[Any, ...]) -> List[Tuple]:
                query = f"SELECT * FROM {tableName} WHERE {condition}"
                return super().fatchAllByCondition(query, condition, values)

        #       
        def update(self, tableName: str, setValues: str, condition: str, values: Tuple[Any, ...]):
                query = f"UPDATE {tableName} SET {setValues} WHERE {condition}"
                self.cursor.execute(query, values)
                self.connection.commit()

        #
        def delete(self, tableName: str, condition: str, values: Tuple[Any, ...]):
                query = f"DELETE FROM {tableName} WHERE {condition}"
                self.cursor.execute(query, values)
                self.connection.commit()

        #
        def close(self):
                super().close()
