
from dataclasses import dataclass

@dataclass
class PriceItem:

    #
    symbol: str
    exchange: str

    #       1d, 4h, 1h, 30m, 15m, 5m, 1m
    timeframe: str

    #
    timestamp : int
    open : float
    high : float
    low : float
    close : float
    volume : float

    def toDict( self ):
        return {
            'symbol' : self.symbol,
            'exchange' : self.exchange,
            'timeframe' : self.timeframe,
            'timestamp': self.timestamp,
            'open': self.open,
            'high': self.high,
            'low': self.low,
            'close': self.close,
            'volume': self.volume
        }