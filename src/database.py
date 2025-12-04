from typing import List, Optional
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import sessionmaker, scoped_session
from contextlib import contextmanager


from entities.commons.registry import mapper_registry
from utils.log_util import LogUtil
from utils.yml_config_util import YmlConfigUtil


@contextmanager
def get_session():
    """
    返回一个新的 session 实例，线程安全。
    engine 和 sessionmaker 只初始化一次，使用 scoped_session 为每个线程生成独立 session。
    """
    try:
        # 初始化 engine 和 sessionmaker（线程安全缓存）
        if not hasattr(get_session, "_SessionLocal"):
            database_url = YmlConfigUtil.load_string("database.url", "")
            database_pool_size = YmlConfigUtil.load_int("database.pool_size", 100)
            database_echo = YmlConfigUtil.load_bool("database.echo", False)

            # 创建 engine
            engine = create_engine(
                database_url,
                echo=database_echo,
                pool_size=database_pool_size,
                max_overflow=5,
                pool_timeout=30,
                pool_recycle=3600,
                pool_pre_ping=True,
            )

            # tables = mapper_registry.metadata.tables.keys()
            # print("database tables:")
            # print(tables)  # 这里应该包含 'analysis_results'
            mapper_registry.metadata.create_all(bind=engine)

            # 使用 scoped_session 确保每个线程独立 session
            get_session._SessionLocal = scoped_session(sessionmaker(bind=engine))

        # 获取线程独立 session
        session = get_session._SessionLocal()
        try:
            yield session
            #   此时程序会交给调用者执行，配合 with，例如：
            #   with get_session() as session:
            #   当 with 块执行完，无论该块内是否有异常，最终都会继续执行 finally 里的代码
        finally:
            session.close()  # 关闭 session，释放连接
            get_session._SessionLocal.remove()  # 移除线程本地 session

    except SQLAlchemyError as e:
        LogUtil.exception("get_session :: failed to create session.")
        raise RuntimeError("get_session :: failed to create session.") from e


#
#   pandas 从数据库读取数据
#   df = query_with_pandas("SELECT * FROM your_table WHERE pair = %(pair)s", {'pair': 'BTCUSDT'})
#   print(df.head())
#
def query_with_pandas(sql: str, params: dict) -> pd.DataFrame:

    with get_session() as session:
        try:
            #   获取底层 connection 并用 pandas 读取
            with session.connection() as connection:
                df = pd.read_sql(sql, connection, params=params)
                return df
        except SQLAlchemyError as e:
            LogUtil.exception(
                "query_with_pandas :: database query exception : ", str(e)
            )
        except Exception as e:
            LogUtil.exception("query_with_pandas :: other exception : ", str(e))
        # finally:
        #     if "session" in locals():
        #         session.close()


#
#   查询多条记录，返回 List
#
def query_all_with_sql(sql: str, params: dict) -> List[dict]:
    with get_session() as session:
        try:
            rows = session.execute(sql, params=params).fetchall()
            if rows:
                return rows
            else:
                #   如果没有查询到结果，rows 将会是一个空列表：[]
                return []
        except SQLAlchemyError as e:
            LogUtil.exception(
                "query_all_with_sql :: database query exception : ", str(e)
            )
        except Exception as e:
            LogUtil.exception("query_all_with_sql :: other exception : ", str(e))
        # finally:
        #     if "session" in locals():
        #         session.close()


#
#   查询一个记录，返回具体的记录
#
# @profile
def query_one_with_sql(sql: str, params: dict) -> Optional[dict]:
    with get_session() as session:
        try:
            row = session.execute(sql, params=params).fetchone()
            if row:
                return row
            else:
                #   如果没有查询到结果，row 为 None
                return None
        except SQLAlchemyError as e:
            LogUtil.exception(
                "query_one_with_sql :: database query exception : ", str(e)
            )
        except Exception as e:
            LogUtil.exception("query_one_with_sql :: other exception : ", str(e))
        # finally:
        #     if "session" in locals():
        #         session.close()
