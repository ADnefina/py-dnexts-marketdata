import ccxt
import pydash as _

from downloaders.base_downloader import BaseDownloader
from utils import YmlConfigUtil


#
#   class BinanceDownloader
#
class BinanceDownloader(BaseDownloader):
    def __init__(self):

        super().__init__()

        # 交易所名称
        self.exchange = "binance"

        #
        enable_proxies = YmlConfigUtil.load_bool(f"proxies.enable")
        proxies_http = YmlConfigUtil.load_string(f"proxies.http")
        proxies_https = YmlConfigUtil.load_string(f"proxies.https")

        # 连接 Binance
        exchange_config = {
            #   30秒超时
            "timeout": 30000,
            #   自动限制请求频率，防止触发交易所的限速机制
            "enableRateLimit": True,
        }
        if enable_proxies:
            # 添加代理
            exchange_config["proxies"] = {
                "http": proxies_http,
                "https": proxies_https,
            }
        self.downloader = ccxt.binance(exchange_config)
        self.defaultSince = self.downloader.parse8601("2017-01-01T80:00:00Z")

    #   start
    def start(self):
        #   所有支持的交易所
        print(ccxt.exchanges)

        #
        validate_data = False
        pairs = YmlConfigUtil.load_object(f"pairs")
        timeframes = YmlConfigUtil.load_object(f"timeframes")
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
                        print(f"✅ 数据完整性校验通过")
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
