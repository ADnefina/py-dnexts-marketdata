# user_service.py
from datetime import datetime, timezone
from typing import List, Optional, Tuple

import pandas as pd
from sqlalchemy import func, select, text
from database import get_session
from entities import Prices
from models import PriceItem
import pydash as _

from utils import DatetimeUtil


class PgPriceService:
    def __init__(self):
        self.session = get_session()

    #   add price
    def add_price(self, price: PriceItem) -> bool:

        if price is None or not isinstance(price, PriceItem):
            raise ValueError(f"PriceService.add_price :: invalid price: {price}")

        #   check if the item already exists
        existedItem = self.get_price_item(
            price.symbol, price.exchange, price.timeframe, price.timestamp
        )
        if existedItem is not None:
            return False

        #   获取数据库会话
        session = get_session()

        #    创建新价格对象
        newPrice = Prices()
        newPrice.symbol = price.symbol.strip().lower()
        newPrice.exchange = price.exchange.strip().lower()
        newPrice.timeframe = price.timeframe.strip().lower()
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
    def get_price_item(
        self, symbol: str, exchange: str, timeframe: str, timestamp: int
    ) -> Optional[Prices]:

        if not _.is_string(symbol) or _.is_empty(symbol):
            raise ValueError(f"PriceService.get_price_item :: invalid symbol: {symbol}")

        if not _.is_string(exchange) or _.is_empty(exchange):
            raise ValueError(
                f"PriceService.get_price_item :: invalid exchange: {exchange}"
            )

        if not DatetimeUtil.is_valid_timeframe(timeframe):
            raise ValueError(
                f"PriceService.get_price_item :: invalid timeframe: {timeframe}"
            )

        #   获取数据库会话
        session = get_session()

        #
        stmt = (
            select(Prices)
            .where(
                Prices.symbol == symbol.strip().lower(),
                Prices.exchange == exchange.strip().lower(),
                Prices.timeframe == timeframe.strip().lower(),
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
    def get_price_list(
        self,
        symbol: str,
        exchange: str,
        timeframe: str,
        page: int = 1,
        pageSize: int = 100,
    ) -> List[Prices]:

        if not _.is_string(symbol) or _.is_empty(symbol):
            raise ValueError(f"PriceService.get_price_list :: invalid symbol: {symbol}")

        if not _.is_string(exchange) or _.is_empty(exchange):
            raise ValueError(
                f"PriceService.get_price_list :: invalid exchange: {exchange}"
            )

        if not DatetimeUtil.is_valid_timeframe(timeframe):
            raise ValueError(
                f"PriceService.get_price_list :: invalid timeframe: {timeframe}"
            )

        #
        offset = (page - 1) * pageSize

        #   获取数据库会话
        session = get_session()

        #   构造查询语句
        stmt = (
            select(Prices)
            .where(
                Prices.symbol == symbol.strip().lower(),
                Prices.exchange == exchange.strip().lower(),
                Prices.timeframe == timeframe.strip().lower(),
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
    def get_latest_price(
        self, symbol: str, exchange: str, timeframe: str
    ) -> Optional[Prices]:

        if not _.is_string(symbol) or _.is_empty(symbol):
            raise ValueError(
                f"PriceService.get_latest_price :: invalid symbol: {symbol}"
            )

        if not _.is_string(exchange) or _.is_empty(exchange):
            raise ValueError(
                f"PriceService.get_latest_price :: invalid exchange: {exchange}"
            )

        if not DatetimeUtil.is_valid_timeframe(timeframe):
            raise ValueError(
                f"PriceService.get_latest_price :: invalid timeframe: {timeframe}"
            )

        #   获取数据库会话
        session = get_session()

        #
        stmt = (
            select(Prices)
            .where(
                Prices.symbol == symbol.strip().lower(),
                Prices.exchange == exchange.strip().lower(),
                Prices.timeframe == timeframe.strip().lower(),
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
    def get_time_range(
        self, symbol: str, exchange: str, timeframe: str
    ) -> Optional[Tuple[int, int]]:

        if not _.is_string(symbol) or _.is_empty(symbol):
            raise ValueError(f"PriceService.get_time_range :: invalid symbol: {symbol}")

        if not _.is_string(exchange) or _.is_empty(exchange):
            raise ValueError(
                f"PriceService.get_time_range :: invalid exchange: {exchange}"
            )

        if not DatetimeUtil.is_valid_timeframe(timeframe):
            raise ValueError(
                f"PriceService.get_time_range :: invalid timeframe: {timeframe}"
            )

        #   获取数据库会话
        session = get_session()

        # 假设你已有一个 SQLAlchemy Session 对象 session
        stmt = select(func.min(Prices.timestamp), func.max(Prices.timestamp)).where(
            Prices.symbol == symbol.strip().lower(),
            Prices.exchange == exchange.strip().lower(),
            Prices.timeframe == timeframe.strip().lower(),
        )
        result = session.execute(stmt).one_or_none()

        #   关闭会话
        session.close()

        #   情况 1：result 本身为 None（极端情况）
        if result is None:
            return None

        #
        minTimestamp, maxTimestamp = result

        #   情况 2：字段本身全为 NULL 或没有记录
        if minTimestamp is None or maxTimestamp is None:
            return None

        #   返回查询结果
        return (minTimestamp, maxTimestamp)

    #
    #   数据完整性校验
    #
    def validate_data_integrity(
        self, symbol: str, exchange: str, timeframe: str
    ) -> List[int]:

        if not _.is_string(symbol) or _.is_empty(symbol):
            raise ValueError(
                f"PriceService.validate_data_integrity :: invalid symbol: {symbol}"
            )

        if not _.is_string(exchange) or _.is_empty(exchange):
            raise ValueError(
                f"PriceService.validate_data_integrity :: invalid exchange: {exchange}"
            )

        if not DatetimeUtil.is_valid_timeframe(timeframe):
            raise ValueError(
                f"PriceService.validate_data_integrity :: invalid timeframe: {timeframe}"
            )

        #
        timeRange = self.get_time_range(symbol, exchange, timeframe)
        if timeRange is None:
            return []

        startTime, endTime = timeRange
        if not _.is_number(startTime) or not _.is_number(endTime):
            return []
        if startTime >= endTime:
            return []

        #   获取数据库会话
        session = get_session()

        #   构造期望的时间序列
        utcStartDatetime = pd.to_datetime(startTime, unit="ms", utc=True)
        utcEndDatetime = pd.to_datetime(endTime, unit="ms", utc=True)
        expectedTimes = pd.date_range(
            start=utcStartDatetime, end=utcEndDatetime, freq=timeframe
        )

        #   定义缺失的 timestamp 列表
        missing: List[int] = []
        symbol = symbol.strip().lower()
        exchange = exchange.strip().lower()
        timeframe = timeframe.strip().lower()
        for ts in expectedTimes:
            ts = ts.timestamp() * 1000
            ts = DatetimeUtil.align_timestamp(timestamp=ts, timeframe=timeframe)
            stmt = (
                select(Prices)
                .where(
                    Prices.symbol == symbol,
                    Prices.exchange == exchange,
                    Prices.timeframe == timeframe,
                    Prices.timestamp == ts,
                )
                .limit(1)
            )
            result = session.execute(stmt).scalars().first()
            if None == result:
                #   数据库中没有查到，说明缺失期待的ts
                missing.append(ts)

        #   关闭会话
        session.close()

        return missing
