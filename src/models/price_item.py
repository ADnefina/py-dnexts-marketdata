from dataclasses import dataclass


@dataclass
class PriceItem:

    #
    pair: str  #   BTC/USDT
    exchange: str

    #       1d, 4h, 1h, 30m, 15m, 5m, 1m
    timeframe: str

    #
    timestamp: int  #   毫秒级别的时间戳
    datetime: str  #   yyyy-mm-dd HH:ii:ss 格式的时间字符串
    open: float
    high: float
    low: float
    close: float
    volume: float

    def to_dict(self):
        return {
            "pair": self.pair,
            "exchange": self.exchange,
            "timeframe": self.timeframe,
            "timestamp": self.timestamp,
            "datetime": self.datetime,
            "open": self.open,
            "high": self.high,
            "low": self.low,
            "close": self.close,
            "volume": self.volume,
        }
