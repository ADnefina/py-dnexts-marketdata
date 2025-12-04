from prices.price_binance import PriceBinance
from models.kline import is_valid_kline


def test_get_klines():
    price_binance = PriceBinance()

    symbol = "BTCUSDT"
    interval = "1h"
    start_time = None
    end_time = None
    limit = 100
    klines = price_binance.get_klines(
        symbol=symbol,
        interval=interval,
        start_time=start_time,
        end_time=end_time,
        limit=limit,
    )
    assert klines
    assert isinstance(klines, list)
    if len(klines) > 0:
        for k in klines:
            assert is_valid_kline(k) is None


if __name__ == "__main__":
    test_get_klines()
