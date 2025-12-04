from typing import Optional
from models.tradings.trading_pair import TradingPair
from utils.type_util import TypeUtil


class BrokerUtil:
    @staticmethod
    def is_valid_risk_tolerance(risk_tolerance: float):
        return (
            TypeUtil.is_float(risk_tolerance)
            and risk_tolerance > 0.0
            and risk_tolerance <= 1.0
        )

    @staticmethod
    def is_valid_leverage(leverage: int):
        return TypeUtil.is_int(leverage) and leverage >= 1

    @staticmethod
    def get_quote_asset_from_pair(pair_str: str) -> Optional[str]:
        if not TypeUtil.is_non_empty_str(pair_str):
            return None
        trading_pair: TradingPair = BrokerUtil.parse_trading_pair(pair_str=pair_str)
        if trading_pair:
            return trading_pair.quote_asset
        return None

    @staticmethod
    def parse_trading_pair(pair_str: str) -> Optional[TradingPair]:
        if not TypeUtil.is_non_empty_str(pair_str):
            return None

        if "/" in pair_str:
            base_asset, quote_asset = pair_str.split("/")
            symbol = base_asset + quote_asset
        else:
            base_asset = None
            quote_asset = None
            symbol = pair_str

        return TradingPair(
            base_asset=base_asset.upper(),
            quote_asset=quote_asset.upper(),
            symbol=symbol.upper(),
        )
