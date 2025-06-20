import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

from utils import YmlConfigUtil
from entities import Base


#       读取环境变量
DATABASE_URL = YmlConfigUtil.load_string("database.url", "")
DATABASE_POOL_SIZE = YmlConfigUtil.load_int("database.pool_size", 100)
DATABASE_ECHO = YmlConfigUtil.load_bool("database.echo", False)


#       创建数据库引擎时配置连接池
engine = create_engine(
    DATABASE_URL,
    echo=DATABASE_ECHO,
    pool_size=DATABASE_POOL_SIZE,  # 池中保留的最大连接数
    max_overflow=5,  # 连接池溢出允许的最大连接数
    pool_timeout=30,  # 连接池中没有连接时的超时时间
    pool_recycle=3600,  # 连接池中的连接会在每 3600 秒重新连接一次
)


#       创建 Session 类
SessionLocal = sessionmaker(bind=engine)


def get_session():
    """
    返回一个新的 session 实例，确保每次请求一个新的连接。
    """
    return SessionLocal()


def init_db():
    """
    初始化数据库（创建表等）。
    可以在项目启动时调用此方法，确保所有表已经创建。
    """
    Base.metadata.create_all(engine)
