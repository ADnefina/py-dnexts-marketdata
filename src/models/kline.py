from datetime import datetime, timezone
from pydantic import BaseModel, Field, computed_field
from typing import List, Optional

ISO_TIME_FORMAT = "%Y-%m-%d %H:%M:%S"


class Kline(BaseModel):
    #   必填项
    open_timestamp: int = Field(..., description="开盘时间戳（毫秒级时间戳）")
    close_timestamp: int = Field(..., description="收盘时间戳（毫秒级时间戳）")
    open: float = Field(..., description="开盘价格")
    high: float = Field(..., description="最高价格")
    low: float = Field(..., description="最低价格")
    close: float = Field(..., description="收盘价格")

    #   选填项
    volume: float = Field(0.0, description="成交额")
    quote_asset_volume: float = Field(0.0, description="成交额")
    number_of_trades: int = Field(0, description="成交笔数")
    taker_buy_volume: float = Field(0, description="主动买入成交量")
    taker_buy_quote_volume: float = Field(0, description="主动买入成交额")
    ignore: str = Field(None, description="K线开盘时间（毫秒级时间戳）")

    # —— 自动计算的 datetime —— #
    @computed_field(return_type=int)
    def timestamp(self) -> int:
        return self.open_timestamp

    # @computed_field(return_type=datetime)
    # def datetime(self) -> datetime:
    #     return self.open_datetime

    @computed_field(return_type=datetime)
    def open_datetime(self) -> datetime:
        return datetime.fromtimestamp(self.open_timestamp / 1000, tz=timezone.utc)

    @computed_field(return_type=datetime)
    def close_datetime(self) -> datetime:
        return datetime.fromtimestamp(self.close_timestamp / 1000, tz=timezone.utc)

    # —— 自动计算的格式化字符串 —— #
    @computed_field(return_type=str)
    def open_datetime_str(self) -> str:
        return datetime.fromtimestamp(
            self.open_timestamp / 1000, tz=timezone.utc
        ).strftime(ISO_TIME_FORMAT)

    @computed_field(return_type=str)
    def close_datetime_str(self) -> str:
        return datetime.fromtimestamp(
            self.close_timestamp / 1000, tz=timezone.utc
        ).strftime(ISO_TIME_FORMAT)


def is_valid_kline(item: Kline) -> Optional[List[str]]:
    """
    Returns:
        None    成功
        List    返回一个错误列表
    """
    method_name = "is_valid_kline"
    errors = []
    if not isinstance(item, Kline):
        return [f"{ method_name } :: invalid item"]

    # 1. 时间逻辑
    if item.close_timestamp <= item.open_timestamp:
        errors.append(
            f"{ method_name } :: close_timestamp must be greater than open_timestamp"
        )

    # 2. 价格逻辑
    if not (item.low <= item.open <= item.high):
        errors.append(f"{ method_name } :: open price not within low/high")
    if not (item.low <= item.close <= item.high):
        errors.append(f"{ method_name } :: close price not within low/high")
    if item.low < 0 or item.high < 0 or item.open < 0 or item.close < 0:
        errors.append(f"{ method_name } :: prices must be non-negative")

    # 3. 成交量
    if (
        item.volume < 0
        or item.quote_asset_volume < 0
        or item.taker_buy_volume < 0
        or item.taker_buy_quote_volume < 0
    ):
        errors.append(f"{ method_name } :: volumes must be non-negative")

    # 4. 成交笔数
    if item.number_of_trades < 0:
        errors.append(f"{ method_name } :: number_of_trades must be non-negative")

    #
    return errors if len(errors) > 0 else None
