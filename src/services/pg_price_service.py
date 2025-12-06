# user_service.py
from typing import List, Optional, Tuple

import pandas as pd
from sqlalchemy import func, select, text
from database import get_session
from entities.prices import Prices
from models.price_item import PriceItem
import pydash as _

from utils.timeframe_util import TimeframeUtil


class PgPriceService:
    def __init__(self):
        self.session = get_session()

    #   add price
    def add_price(self, price: PriceItem) -> bool:

        if price is None or not isinstance(price, PriceItem):
            raise ValueError(f"PriceService.add_price :: invalid price: {price}")

        with get_session() as session:
            with session.begin():  # 自动事务管理
                res = session.execute(
                    text(
                        """
                        INSERT INTO prices 
                            ( pair,   exchange,  timeframe,  timestamp,  open_timestamp,  close_timestamp,   open_datetime,   close_datetime,  open,  high,  low,  close,  volume )
                        VALUES 
                            ( :pair, :exchange, :timeframe, :timestamp, :open_timestamp, :close_timestamp,  :open_datetime,  :close_datetime, :open, :high, :low, :close, :volume )
                        ON CONFLICT 
                            ( pair, exchange, timeframe, timestamp )
                        DO UPDATE SET 
                            open   = EXCLUDED.open,     -- 想插入的新值存放在 EXCLUDED 虚拟表中
                            high   = EXCLUDED.high,
                            low    = EXCLUDED.low,
                            close  = EXCLUDED.close,
                            volume = EXCLUDED.volume
                        RETURNING id                            -- 💚 无论是否有冲突，都会返回 id
                        """
                    ),
                    {
                        "pair": price.pair.strip().lower(),
                        "exchange": price.exchange.strip().lower(),
                        "timeframe": price.timeframe.strip().lower(),
                        "timestamp": price.timestamp,
                        "open_timestamp": price.open_timestamp,
                        "close_timestamp": price.close_timestamp,
                        "open_datetime": price.open_datetime,
                        "close_datetime": price.close_datetime,
                        "open": price.open,
                        "high": price.high,
                        "low": price.low,
                        "close": price.close,
                        "volume": price.volume,
                    },
                )
                row = res.first()
                return row[0] if row else None

        return True

    #   get price item
    def get_price_item(
        self, pair: str, exchange: str, timeframe: str, timestamp: int
    ) -> Optional[Prices]:

        if not _.is_string(pair) or _.is_empty(pair):
            raise ValueError(f"PriceService.get_price_item :: invalid pair: {pair}")

        if not _.is_string(exchange) or _.is_empty(exchange):
            raise ValueError(
                f"PriceService.get_price_item :: invalid exchange: {exchange}"
            )

        if not TimeframeUtil.is_valid_timeframe(timeframe):
            raise ValueError(
                f"PriceService.get_price_item :: invalid timeframe: {timeframe}"
            )

        with get_session() as session:
            # 使用 ORM 查询
            stmt = (
                select(Prices)
                .where(
                    Prices.pair == pair.strip().lower(),
                    Prices.exchange == exchange.strip().lower(),
                    Prices.timeframe == timeframe.strip().lower(),
                    Prices.timestamp == timestamp,
                )
                .order_by(Prices.timestamp.desc())
                .limit(1)
            )
            row = (
                session.execute(stmt).scalars().first()
            )  # .scalars() 返回 ORM 映射对象
            if row:
                # row 会自动映射为 Prices
                return row
        #
        return None

    #
    #   get price list
    #   @param pair 交易对
    #   @param exchange 交易所
    #
    def get_price_list(
        self,
        pair: str,
        exchange: str,
        timeframe: str,
        page: int = 1,
        pageSize: int = 100,
    ) -> List[Prices]:

        if not _.is_string(pair) or _.is_empty(pair):
            raise ValueError(f"PriceService.get_price_list :: invalid pair: {pair}")

        if not _.is_string(exchange) or _.is_empty(exchange):
            raise ValueError(
                f"PriceService.get_price_list :: invalid exchange: {exchange}"
            )

        if not TimeframeUtil.is_valid_timeframe(timeframe):
            raise ValueError(
                f"PriceService.get_price_list :: invalid timeframe: {timeframe}"
            )

        #
        offset = (page - 1) * pageSize

        with get_session() as session:
            # 使用 ORM 查询
            stmt = (
                select(Prices)
                .where(
                    Prices.pair == pair.strip().lower(),
                    Prices.exchange == exchange.strip().lower(),
                    Prices.timeframe == timeframe.strip().lower(),
                )
                .order_by(Prices.timestamp.desc())
                .offset(offset)
                .limit(pageSize)
            )
            row = session.execute(stmt).scalars().all()  # .scalars() 返回 ORM 映射对象
            if row:
                # row 会自动映射为 Prices
                return row
        #
        return None

    #
    def get_latest_price(
        self, pair: str, exchange: str, timeframe: str
    ) -> Optional[Prices]:
        """
        Returns:
            如果超过两条记录返回倒数第二条，如果只有一条记录返回最后一个，否则返回 None
        """
        if not _.is_string(pair) or _.is_empty(pair):
            raise ValueError(f"PriceService.get_latest_price :: invalid pair: {pair}")

        if not _.is_string(exchange) or _.is_empty(exchange):
            raise ValueError(
                f"PriceService.get_latest_price :: invalid exchange: {exchange}"
            )

        if not TimeframeUtil.is_valid_timeframe(timeframe):
            raise ValueError(
                f"PriceService.get_latest_price :: invalid timeframe: {timeframe}"
            )

        with get_session() as session:
            # 使用 ORM 查询
            stmt = (
                select(Prices)
                .where(
                    Prices.pair == pair.strip().lower(),
                    Prices.exchange == exchange.strip().lower(),
                    Prices.timeframe == timeframe.strip().lower(),
                )
                .order_by(Prices.timestamp.desc())
                .limit(2)
            )
            # .scalars() 返回 ORM 映射对象
            # row 会自动映射为 Prices
            rows = session.execute(stmt).scalars().all()
            if isinstance(rows, list):
                # 两条或更多时，rows 已经按 timestamp DESC 排序：
                if len(rows) >= 2:
                    # rows[1] → 倒数第二个
                    return rows[1]
                elif len(rows) == 1:
                    # rows[0] → 最新
                    return rows[0]
        #
        return None

    #
    #   查询指定 pair, exchange, timeframe 的时间范围
    #
    def get_time_range(
        self, pair: str, exchange: str, timeframe: str
    ) -> Optional[Tuple[int, int]]:

        if not _.is_string(pair) or _.is_empty(pair):
            raise ValueError(f"PriceService.get_time_range :: invalid pair: {pair}")

        if not _.is_string(exchange) or _.is_empty(exchange):
            raise ValueError(
                f"PriceService.get_time_range :: invalid exchange: {exchange}"
            )

        if not TimeframeUtil.is_valid_timeframe(timeframe):
            raise ValueError(
                f"PriceService.get_time_range :: invalid timeframe: {timeframe}"
            )

        #   获取数据库会话
        result = None
        with get_session() as session:
            # 假设你已有一个 SQLAlchemy Session 对象 session
            stmt = select(func.min(Prices.timestamp), func.max(Prices.timestamp)).where(
                Prices.pair == pair.strip().lower(),
                Prices.exchange == exchange.strip().lower(),
                Prices.timeframe == timeframe.strip().lower(),
            )
            result = session.execute(stmt).one_or_none()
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
        self, pair: str, exchange: str, timeframe: str
    ) -> List[int]:

        if not _.is_string(pair) or _.is_empty(pair):
            raise ValueError(
                f"PriceService.validate_data_integrity :: invalid pair: {pair}"
            )

        if not _.is_string(exchange) or _.is_empty(exchange):
            raise ValueError(
                f"PriceService.validate_data_integrity :: invalid exchange: {exchange}"
            )

        if not TimeframeUtil.is_valid_timeframe(timeframe):
            raise ValueError(
                f"PriceService.validate_data_integrity :: invalid timeframe: {timeframe}"
            )

        #
        timeRange = self.get_time_range(pair, exchange, timeframe)
        if timeRange is None:
            return []

        startTime, endTime = timeRange
        if not _.is_number(startTime) or not _.is_number(endTime):
            return []
        if startTime >= endTime:
            return []

        #   获取数据库会话
        missing: List[int] = []
        with get_session() as session:
            #   构造期望的时间序列
            utcStartDatetime = pd.to_datetime(startTime, unit="ms", utc=True)
            utcEndDatetime = pd.to_datetime(endTime, unit="ms", utc=True)
            expectedTimes = pd.date_range(
                start=utcStartDatetime, end=utcEndDatetime, freq=timeframe
            )

            #   定义缺失的 timestamp 列表
            pair = pair.strip().lower()
            exchange = exchange.strip().lower()
            timeframe = timeframe.strip().lower()
            for ts in expectedTimes:
                ts = ts.timestamp() * 1000
                ts = TimeframeUtil.align_timestamp(timestamp=ts, timeframe=timeframe)
                stmt = (
                    select(Prices)
                    .where(
                        Prices.pair == pair,
                        Prices.exchange == exchange,
                        Prices.timeframe == timeframe,
                        Prices.timestamp == ts,
                    )
                    .limit(1)
                )
                result = session.execute(stmt).scalars().first()
                if result is None:
                    #   数据库中没有查到，说明缺失期待的ts
                    missing.append(ts)
        #
        return missing
