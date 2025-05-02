# user_service.py
from datetime import datetime, timezone
from typing import List, Optional, Tuple

import pandas as pd
from sqlalchemy import func, select, text
from database import getSession
from entities import Prices
from models import PriceItem
import pydash as _

from utils import DatetimeUtil


class PriceService:
    def __init__(self):
        self.session = getSession()

    #   add price
    def addPrice(self, price: PriceItem) -> bool:

        #   check if the item already exists
        existedItem = self.getPriceItem(
            price.symbol, price.exchange, price.timeframe, price.timestamp
        )
        if existedItem is not None:
            return False

        #   获取数据库会话
        session = getSession()

        #    创建新价格对象
        newPrice = Prices()
        newPrice.symbol = price.symbol
        newPrice.exchange = price.exchange
        newPrice.timeframe = price.timeframe
        newPrice.timestamp = price.timestamp
        newPrice.open = price.open
        newPrice.high = price.high
        newPrice.low = price.low
        newPrice.close = price.close
        newPrice.volume = price.volume

        #   添加到数据库会话
        session.add(newPrice)
        session.commit()

        #   关闭会话
        session.close()

        return True

    #   get price item
    def getPriceItem(
        self, symbol: str, exchange: str, timeframe: str, timestamp: int
    ) -> Optional[Prices]:

        #   获取数据库会话
        session = getSession()

        #
        stmt = (
            select(Prices)
            .where(
                Prices.symbol == symbol,
                Prices.exchange == exchange,
                Prices.timeframe == timeframe,
                Prices.timestamp == timestamp,
            )
            .order_by(Prices.timestamp.desc())
            .limit(1)
        )

        result = session.execute(stmt).scalars().first()

        #   关闭会话
        session.close()

        #   返回查询结果
        return result

    #
    #   get price list
    #   @param symbol 交易对
    #   @param exchange 交易所
    #
    def getPriceList(
        self,
        symbol: str,
        exchange: str,
        timeframe: str,
        page: int = 1,
        pageSize: int = 100,
    ) -> List[Prices]:

        offset = (page - 1) * pageSize

        #   获取数据库会话
        session = getSession()

        #   构造查询语句
        stmt = (
            select(Prices)
            .where(
                Prices.symbol == symbol,
                Prices.exchange == exchange,
                Prices.timeframe == timeframe,
            )
            .order_by(Prices.timestamp.desc())  # 可以根据需求改成升序
            .offset(offset)
            .limit(pageSize)
        )

        #   执行查询语句
        result = session.execute(stmt).scalars().all()

        #   关闭会话
        session.close()

        #   返回查询结果
        return result

    #
    def getLatestPrice(
        self, symbol: str, exchange: str, timeframe: str
    ) -> Optional[Prices]:

        #   获取数据库会话
        session = getSession()

        #
        stmt = (
            select(Prices)
            .where(
                Prices.symbol == symbol,
                Prices.exchange == exchange,
                Prices.timeframe == timeframe,
            )
            .order_by(Prices.timestamp.desc())
            .limit(1)
        )

        result = session.execute(stmt).scalars().first()

        #   关闭会话
        session.close()

        #   返回查询结果
        return result

    #
    #   查询指定 symbol, exchange, timeframe 的时间范围
    #
    def getTimeRange(
        self, symbol: str, exchange: str, timeframe: str
    ) -> Optional[Tuple[int, int]]:
        #   获取数据库会话
        session = getSession()

        # 假设你已有一个 SQLAlchemy Session 对象 session
        stmt = select(func.min(Prices.timestamp), func.max(Prices.timestamp))
        result = session.execute(stmt).one_or_none()

        #   情况 1：result 本身为 None（极端情况）
        if result is None:
            return None

        #
        minTimestamp, maxTimestamp = result

        #   情况 2：字段本身全为 NULL 或没有记录
        if minTimestamp is None or maxTimestamp is None:
            return None

        #   关闭会话
        session.close()

        #   返回查询结果
        return (minTimestamp, maxTimestamp)

    #
    #   数据完整性校验
    #
    def validateDataIntegrity(
        self, symbol: str, exchange: str, timeframe: str
    ) -> List[int]:

        if not DatetimeUtil.isValidTimeframe(timeframe):
            raise ValueError(
                f"PriceService.validateDataIntegrity :: invalid timeframe: {timeframe}"
            )

        timeRange = self.getTimeRange(symbol, exchange, timeframe)
        if timeRange is None:
            return []

        startTime, endTime = timeRange
        if (
            not _.is_number(startTime)
            or not _.is_number(endTime)
            or startTime >= endTime
        ):
            return []

        #   获取数据库会话
        session = getSession()

        #   构造查询语句
        stmt = (
            select(Prices)
            .where(
                Prices.symbol == symbol,
                Prices.exchange == exchange,
                Prices.timeframe == timeframe,
            )
            .order_by(Prices.timestamp.asc())
        )

        #   执行查询语句
        result = session.execute(stmt).scalars().all()

        #   关闭会话
        session.close()

        #   如果数据库中没有数据，则返回空列表（表示没有缺失值）
        if not result:
            return []

        #
        actualTimes = pd.to_datetime(
            [row.timestamp for row in result], unit="ms", utc=True
        )

        # 对齐到最近的间隔点（可选）
        # actual_times = actual_times.round(timeframe)

        #   构造期望的时间序列
        utcStartDatetime = pd.to_datetime(startTime, unit="ms", utc=True)
        utcEndDatetime = pd.to_datetime(endTime, unit="ms", utc=True)
        expectedTimes = pd.date_range(
            start=utcStartDatetime, end=utcEndDatetime, freq=timeframe
        )

        # 找出缺失点
        missing = sorted(set(expectedTimes) - set(actualTimes))

        return missing
