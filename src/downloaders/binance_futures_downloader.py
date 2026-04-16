from typing import List, Optional
from downloaders.base_downloader import BaseDownloader
from models.kline import Kline
from models.price_item import PriceItem
from models.tradings.trading_pair import TradingPair
from prices.price_binance import PriceBinance
from services.pg_price_service import PgPriceService
from utils.broker_util import BrokerUtil
from utils.datetime_util import DatetimeUtil
from utils.log_util import LogUtil
from utils.sys_util import SysUtil
from utils.timeframe_util import TimeframeUtil
from utils.type_util import TypeUtil
from utils.yml_config_util import YmlConfigUtil


class BinanceFuturesDownloader(BaseDownloader):
    def __init__(self):

        super().__init__()

        #   初始化 PriceService
        self.priceService = PgPriceService()
        self.price_binance = PriceBinance()

        # 交易所名称
        self.exchange = "binance-futures"

        # v1 = self.downloader.parse8601("2017-01-01T80:00:00Z")
        self.default_since = DatetimeUtil.iso_to_timestamp(
            src_time="2017-01-01 00:00:00"
        )

    def get_rate_limit(self) -> int:
        """
        交易所频率限制，防止被封。整数属性（单位：毫秒）
        交易所请求的最小时间间隔，防止你请求过快被交易所封 IP
        API 的默认值是 50 毫秒
        """
        return 90

    #   start
    def start(self):

        #
        validate_data = False
        pairs = YmlConfigUtil.load_object("pairs")
        timeframes = YmlConfigUtil.load_object("timeframes")
        for pair in pairs:
            exchange = pair["exchange"]
            if exchange != self.exchange:
                continue

            pair = pair["pair"]
            for tf in timeframes:
                timeframe = tf["timeframe"]
                since = tf["since"]
                limit = tf["limit"]

                print(
                    f"⚡️ 开始下载 exchange={self.exchange}, pair={pair}, timeframe={timeframe}, since={since}, limit={limit} 数据..."
                )
                self.fetch_all_pairs(
                    pair=pair, timeframe=timeframe, since=since, limit=limit
                )

                if validate_data:
                    print(
                        f"⚡️ 正在验证 {pair} {timeframe}, {since}, {limit} 数据完整性..."
                    )
                    missing = self.priceService.validate_data_integrity(
                        pair=pair,
                        exchange=self.exchange,
                        timeframe=timeframe,
                    )
                    if not missing:
                        print("✅ 数据完整性校验通过")
                    else:
                        print(f"⚠️ 缺失数据：{missing}")
                        print(
                            f"🌀 重新下载 {pair} {timeframe}, {since}, {limit} 数据..."
                        )
                        self.fetch_all_missing(
                            missing=missing, pair=pair, timeframe=timeframe
                        )
                #
                print("")

            #
            # self.fetch_all_pairs(pair="BTC/USDT", timeframe="1d", since=0, limit=1000)
            # self.fetch_all_pairs(pair="BTC/USDT", timeframe="4h", since=0, limit=1000)
            # self.fetch_all_pairs(pair="BTC/USDT", timeframe="1h", since=0, limit=1000)

    def stop(self):
        pass

    def validate(self):
        pass

    def fetch_klines(
        self,
        pair: str,
        timeframe: str,
        since: int,
        limit: int = 1000,
    ) -> Optional[List[PriceItem]]:
        method_name = f"{ self.__class__.__name__ }.{ SysUtil.current_method_name() }"
        if not TypeUtil.is_non_empty_str(pair):
            raise ValueError(f"{ method_name } :: invalid pair={ pair }")
        if not TimeframeUtil.is_valid_timeframe(timeframe=timeframe):
            raise ValueError(f"{ method_name } :: invalid timeframe={ timeframe }")
        if not DatetimeUtil.is_valid_millisecond_timestamp(timestamp=since):
            raise ValueError(f"{ method_name } :: invalid since={ since }")
        if not TypeUtil.is_int(limit) or limit <= 0:
            raise ValueError(f"{ method_name } :: invalid limit={ limit }")

        trading_pair: TradingPair = BrokerUtil.parse_trading_pair(pair_str=pair)
        if trading_pair is None:
            raise ValueError(
                f"{ method_name } :: invalid trading_pair={ trading_pair }"
            )

        try:
            ohlcv_list: List[Kline] = self.price_binance.get_klines(
                symbol=trading_pair.symbol,
                interval=timeframe,
                start_time=since,
                end_time=None,
                limit=limit,
            )
            if ohlcv_list is None:
                LogUtil.warning(
                    f"{ method_name } :: failed to fetch klines, pair={ pair }, timeframe={ timeframe }, since={ since }, limit={ limit }"
                )
                return None

            return [
                PriceItem(
                    **ohlcv_item.model_dump(),
                    pair=pair,
                    exchange=self.exchange,
                    timeframe=timeframe,
                )
                for ohlcv_item in ohlcv_list
            ]
        except Exception as e:
            LogUtil.exception(f"{ method_name } :: exception={ str(e) }")
        #
        return None
