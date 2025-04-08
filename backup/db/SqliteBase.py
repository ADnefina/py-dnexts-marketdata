import sqlite3
from typing import Any, List, Tuple

class SqliteBase:
        def __init__(self, dbFile : str):
                self.__dbFile = dbFile
                self.connection = sqlite3.connect(self.__dbFile)
                self.cursor = self.connection.cursor()

        def close(self):
                self.cursor.close()
                self.connection.close()

        #       execute sql with params
        def execute(self, sql : str, params=None):
                if params is None:
                        self.cursor.execute(sql)
                else:
                        self.cursor.execute(sql, params)
                self.connection.commit()

        #       fetch all rows
        def fetchAll(self, sql : str ) -> List[Tuple]:
                self.cursor.execute( sql )
                return self.cursor.fetchall()

        #       fetch all rows by condition
        def fetchAllByCondition(self, sql: str, condition: str, values: Tuple[Any, ...]) -> List[Tuple]:
                return self.cursor.fetch_by_condition(sql, values)

        #       fetch one row
        def fetchOne(self, sql : str ) -> Tuple:
                self.cursor.execute( sql )
                return self.cursor.fetchone()



