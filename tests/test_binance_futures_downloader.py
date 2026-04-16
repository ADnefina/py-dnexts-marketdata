from downloaders.binance_futures_downloader import BinanceFuturesDownloader
from models.kline import Kline
from utils.log_util import LogUtil


class FakePriceBinance:
    def __init__(self, klines):
        self.klines = klines
        self.calls = []

    def get_klines(self, symbol, interval, start_time, end_time, limit):
        self.calls.append(
            {
                "symbol": symbol,
                "interval": interval,
                "start_time": start_time,
                "end_time": end_time,
                "limit": limit,
            }
        )
        return self.klines


def build_downloader(klines):
    downloader = BinanceFuturesDownloader.__new__(BinanceFuturesDownloader)
    downloader.exchange = "binance-futures"
    downloader.price_binance = FakePriceBinance(klines)
    return downloader


def test_fetch_klines_returns_none_when_client_returns_none(monkeypatch):
    messages = []
    monkeypatch.setattr(LogUtil, "warning", lambda message: messages.append(message))
    downloader = build_downloader(None)

    result = downloader.fetch_klines(
        pair="BTC/USDT",
        timeframe="1h",
        since=1700000000000,
        limit=100,
    )

    assert result is None
    assert "failed to fetch klines" in messages[0]


def test_fetch_klines_converts_klines_to_price_items():
    kline = Kline(
        open_timestamp=1700000000000,
        close_timestamp=1700003599999,
        open=100.0,
        high=110.0,
        low=90.0,
        close=105.0,
        volume=123.0,
        ignore="0",
    )
    downloader = build_downloader([kline])

    result = downloader.fetch_klines(
        pair="BTC/USDT",
        timeframe="1h",
        since=1700000000000,
        limit=100,
    )

    assert len(result) == 1
    assert result[0].pair == "BTC/USDT"
    assert result[0].exchange == "binance-futures"
    assert result[0].timeframe == "1h"
    assert result[0].open_timestamp == 1700000000000
