from dataclasses import dataclass


@dataclass
class TradingPair:
    base_asset: str
    quote_asset: str
    symbol: str


def is_valid_precision_info(obj) -> bool:
    if not isinstance(obj, TradingPair):
        return False
    if not isinstance(obj.base_asset, str):
        return False
    if not isinstance(obj.quote_asset, str):
        return False
    if not isinstance(obj.symbol, str):
        return False

    return True


# 实例
# btc_usdt = TradingPair(base_asset="BTC", quote_asset="USDT", symbol="BTCUSDT")
