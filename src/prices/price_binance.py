import time
from typing import Any, List, Optional


from binance.um_futures import UMFutures

from models.kline import Kline
from models.tradings.symbol_info import SymbolInfo
from utils.datetime_util import DatetimeUtil
from utils.log_util import LogUtil
from utils.sys_util import SysUtil
from utils.type_util import TypeUtil
from utils.yml_config_util import YmlConfigUtil


class PriceBinance:
    """
    pip install binance-futures-connector

    合约交易官方文档：
    https://developers.binance.com/docs/zh-CN/derivatives/usds-margined-futures/trade/rest-api
    """

    def __init__(self):
        super().__init__()

        method_name = f"{ self.__class__.__name__ }.{ SysUtil.current_method_name() }"
        # U本位永续合约 (UMFutures)
        base_url = YmlConfigUtil.load_string(
            "brokers.binance.base_url", "https://fapi.binance.com"
        )
        api_key = YmlConfigUtil.load_string("brokers.binance.api_key", "")
        api_secret = YmlConfigUtil.load_string("brokers.binance.api_secret", "")
        if not TypeUtil.is_non_empty_str(base_url):
            raise ValueError(f"{ method_name } :: invalid base_url={ base_url }")
        if not TypeUtil.is_non_empty_str(api_key):
            raise ValueError(f"{ method_name } :: invalid api_key={ api_key }")
        if not TypeUtil.is_non_empty_str(api_secret):
            raise ValueError(f"{ method_name } :: invalid api_secret={ api_secret }")

        # 创建客户端
        self.client = UMFutures(key=api_key, secret=api_secret, base_url=base_url)

    def get_server_timestamp(self) -> Optional[int]:
        """
        返回交易所服务器时间，13位 int 值，毫秒（milliseconds）
        """
        method_name = f"{ self.__class__.__name__ }.{ SysUtil.current_method_name() }"
        try:
            response = self.client.send_request(
                "GET",
                "/fapi/v1/time",
                None,
            )
            if response and "serverTime" in response:
                ts = int(response["serverTime"])
                if 1e12 < ts < 2e12:  # 毫秒
                    return ts
                elif 1e9 < ts < 2e9:  # 秒
                    return ts * 1000
        except Exception as e:
            LogUtil.error(f"{ method_name } :: exception={ str(e) }")
        #
        return None

    def get_exchange_name(self) -> Optional[str]:
        """返回交易所名称（如 binance、okx）"""
        return "binance"

    #
    #   获取交易所信息
    #
    def query_exchange_info(self) -> Optional[Any]:
        method_name = f"{ self.__class__.__name__ }.{ SysUtil.current_method_name() }"
        try:
            response = self.client.send_request(
                "GET",
                "/fapi/v1/exchangeInfo",
                None,
            )
            return response
        except Exception as e:
            LogUtil.error(f"{ method_name } :: exception={ str(e) }")
        #
        return None

    #
    #   查询精度信息
    #
    def query_symbol_info(self, symbol: str) -> Optional[SymbolInfo]:
        method_name = f"{ self.__class__.__name__ }.{ SysUtil.current_method_name() }"
        if not TypeUtil.is_non_empty_str(symbol):
            raise ValueError(f"{ method_name } :: invalid symbol={ symbol }")

        try:
            # precision_info = None
            info = self.query_exchange_info()
            if info is None or "symbols" not in info:
                return None
            #
            symbol_info = next(
                item for item in info["symbols"] if item["symbol"] == symbol
            )
            if (
                symbol_info is None
                or "pricePrecision" not in symbol_info
                or "quantityPrecision" not in symbol_info
                or "filters" not in symbol_info
            ):
                return None

            price_precision = int(symbol_info["pricePrecision"])
            quantity_precision = int(symbol_info["quantityPrecision"])
            if not isinstance(symbol_info["filters"], list):
                return None

            for filter in symbol_info["filters"]:
                filter_type = filter.get("filterType", None)
                max_qty = filter.get("maxQty", None)
                min_qty = filter.get("minQty", None)
                step_size = filter.get("stepSize", None)
                if (
                    "LOT_SIZE" == filter_type
                    and TypeUtil.is_non_empty_str(max_qty)
                    and TypeUtil.is_non_empty_str(min_qty)
                    and TypeUtil.is_non_empty_str(step_size)
                ):
                    max_qty = float(max_qty)
                    min_qty = float(min_qty)
                    step_size = float(step_size)
                    return SymbolInfo(
                        price_precision=price_precision,
                        quantity_precision=quantity_precision,
                        lot_size_max_qty=max_qty,  #   最大可下单数量
                        lot_size_min_qty=min_qty,  # 最小可下单数量
                        lot_size_step_size=step_size,  #   数量增减步长（必须是 stepSize 的整数倍）
                    )
            #
            return None
        except Exception as e:
            LogUtil.error(f"{ method_name } :: exception={ str(e) }")
        #
        return None

    @staticmethod
    def is_valid_interval(interval: str) -> bool:
        """
        验证 interval 是否为币安 K 线支持的周期。
        返回 True / False
        """
        valid_intervals = {
            "1m",
            "3m",
            "5m",
            "15m",
            "30m",
            "1h",
            "2h",
            "4h",
            "6h",
            "8h",
            "12h",
            "1d",
            "3d",
            "1w",
            "1M",
        }
        return interval in valid_intervals

    def get_klines(
        self,
        symbol: str,
        interval: str,
        start_time: Optional[int] = None,
        end_time: Optional[int] = None,
        limit: Optional[int] = 500,
    ) -> Optional[List[Kline]]:
        """
        https://api.binance.com/fapi/v1/klines?symbol=BTCUSDT&interval=5m&startTime=1765024500000&endTime=1765024799999&limit=1
        Params:
            symbol      - 例如：BTCUSDT
            interval    - K线周期（必须是官方支持的周期），1m, 3m, 5m, 15m, 30m, 1h, 2h, 4h, 6h, 8h, 12h, 1d, 3d, 1w, 1M
            start_time  -
            end_time    -
            limit       -
        """
        method_name = f"{ self.__class__.__name__ }.{ SysUtil.current_method_name() }"
        # symbol_info: SymbolInfo = self.query_symbol_info(symbol=symbol)
        # if symbol_info is None:
        #     raise ValueError(f"{ method_name } :: invalid symbol={ symbol }")
        if not TypeUtil.is_non_empty_str(symbol):
            raise ValueError(f"{ method_name } :: invalid symbol={ symbol }")
        if not self.is_valid_interval(interval=interval):
            raise ValueError(f"{ method_name } :: invalid interval={ interval }")
        if start_time is not None:
            if not DatetimeUtil.is_valid_millisecond_timestamp(timestamp=start_time):
                raise ValueError(
                    f"{ method_name } :: invalid start_time={ start_time }"
                )
        if end_time is not None:
            if not DatetimeUtil.is_valid_millisecond_timestamp(timestamp=end_time):
                raise ValueError(f"{ method_name } :: invalid end_time={ end_time }")
        if not TypeUtil.is_int(limit) or limit <= 0:
            raise ValueError(f"{ method_name } :: invalid limit={ limit }")

        try:
            params = {
                "symbol": symbol,
                "interval": interval,
                "startTime": start_time,
                "endTime": end_time,
                "limit": limit,
            }
            raw_klines = self.client.send_request(
                "GET",
                "/fapi/v1/klines",
                params,
            )
            """
            response =
            [
                [
                    1499040000000,      //  0 开盘时间
                    "0.01634790",       //  1 开盘价
                    "0.80000000",       //  2 最高价
                    "0.01575800",       //  3 最低价
                    "0.01577100",       //  4 收盘价(当前K线未结束的即为最新价)
                    "148976.11427815",  //  5 成交量
                    1499644799999,      //  6 收盘时间
                    "2434.19055334",    //  7 成交额
                    308,                //  8 成交笔数
                    "1756.87402397",    //  9 主动买入成交量
                    "28.46694368",      // 10 主动买入成交额
                    "17928899.62484339" // 11 请忽略该参数
                ]
            ]
            """
            if isinstance(raw_klines, list):
                return [
                    Kline(
                        symbol=symbol,
                        interval=interval,
                        open_timestamp=item[0],  #   开盘时间
                        open=item[1],  #   开盘价
                        high=item[2],  #   最高价
                        low=item[3],  #   最低价
                        close=item[4],  #   收盘价(当前K线未结束的即为最新价)
                        volume=item[5],  #   成交量
                        close_timestamp=item[6],  #   收盘时间
                        quote_asset_volume=item[7],  #   成交额
                        number_of_trades=item[8],  #   成交笔数
                        taker_buy_volume=item[9],  #   主动买入成交量
                        taker_buy_quote_volume=item[10],  #   主动买入成交额
                        ignore=item[11],  #   请忽略该参数
                    )
                    for item in raw_klines
                ]
        except Exception as e:
            LogUtil.error(f"{ method_name } :: exception={ str(e) }")
        #
        return None

    #
    #   最新行情价格等信息
    #
    def get_price(self, symbol: str = "BTCUSDT") -> Optional[float]:
        method_name = f"{ self.__class__.__name__ }.{ SysUtil.current_method_name() }"
        if not TypeUtil.is_non_empty_str(symbol):
            raise ValueError(f"{ method_name } :: invalid symbol={ symbol }")

        try:
            """
            {'symbol': 'BTCUSDT', 'price': '123882.30', 'time': 1759742326944}
            """
            price_object = self.client.ticker_price(symbol="BTCUSDT")
            return float(price_object["price"])
        except Exception as e:
            LogUtil.error(f"{ method_name } :: exception={ str(e) }")
        #
        return None

    #
    #   校正服务器与本地时间后，发送带有签名的请求
    #
    def send_signed_request(self, http_method, url_path, payload=None, special=False):
        method_name = f"{ self.__class__.__name__ }.{ SysUtil.current_method_name() }"
        if payload is None:
            payload = {}

        synced_timestamp = self.get_synced_timestamp()
        if not TypeUtil.is_int(synced_timestamp):
            raise ValueError(f"{ method_name } :: failed to get synced_timestamp")

        payload["timestamp"] = synced_timestamp
        query_string = self.client._prepare_params(payload, special)
        payload["signature"] = self.client._get_sign(query_string)
        return self.client.send_request(http_method, url_path, payload, special)

    def get_synced_timestamp(self) -> Optional[int]:
        server_time = self.get_server_timestamp()
        if not TypeUtil.is_int(server_time):
            return None
        #
        local_time = int(time.time() * 1000)
        offset = server_time - local_time
        return int(time.time() * 1000) + offset
