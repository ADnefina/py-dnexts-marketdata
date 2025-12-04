from dataclasses import dataclass

from models.kline import Kline


class PriceItem(Kline):

    #
    pair: str  #   BTC/USDT
    exchange: str

    #       1d, 4h, 1h, 30m, 15m, 5m, 1m
    timeframe: str
