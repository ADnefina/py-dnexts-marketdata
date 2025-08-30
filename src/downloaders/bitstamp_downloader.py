import ccxt
import pydash as _

from downloaders.base_downloader import BaseDownloader
from utils import YmlConfigUtil


#
#   class BitstampDownloader
#
class BitstampDownloader(BaseDownloader):
    def __init__(self):

        super().__init__()

        # 交易所名称
        self.exchange = "bitstamp"

        #
        proxies_http = YmlConfigUtil.load_string(f"proxies.http")
        proxies_https = YmlConfigUtil.load_string(f"proxies.https")

        # 连接 Binance
        self.downloader = ccxt.bitstamp(
            {
                "proxies": {
                    "http": proxies_http,
                    "https": proxies_https,
                },
                #   30秒超时
                "timeout": 30000,
                #   自动限制请求频率，防止触发交易所的限速机制
                "enableRateLimit": True,
            }
        )
        self.defaultSince = self.downloader.parse8601("2011-08-18T08:00:00Z")

    #   start
    def start(self):
        #   所有支持的交易所
        print(ccxt.exchanges)

        #   装载需要下载同步的交易对信息
        pairs = YmlConfigUtil.load_object(f"pairs.{self.exchange}")
        for pair in pairs:
            symbol = pair["symbol"]
            timeframe = pair["timeframe"]
            since = pair["since"]
            limit = pair["limit"]

            print(
                f"⚡️ 开始下载 exchange={self.exchange}, symbol={symbol}, timeframe={timeframe}, since={since}, limit={limit} 数据..."
            )
            self.fetch_all_symbols(
                symbol=symbol, timeframe=timeframe, since=since, limit=limit
            )

            print(f"⚡️ 正在验证 {symbol} {timeframe}, {since}, {limit} 数据完整性...")
            missing = self.priceService.validate_data_integrity(
                symbol=symbol,
                exchange=self.exchange,
                timeframe=timeframe,
            )
            if not missing:
                print(f"✅ 数据完整性校验通过")
            else:
                print(f"⚠️ 缺失数据：{missing}")
                print(f"🌀 重新下载 {symbol} {timeframe}, {since}, {limit} 数据...")
                self.fetch_all_missing(
                    missing=missing, symbol=symbol, timeframe=timeframe
                )

            print("")

        #
        # self.fetch_all_symbols(symbol="BTC/USDT", timeframe="1d", since=0, limit=1000)
        # self.fetch_all_symbols(symbol="BTC/USDT", timeframe="4h", since=0, limit=1000)
        # self.fetch_all_symbols(symbol="BTC/USDT", timeframe="1h", since=0, limit=1000)

    def stop(self):
        pass

    def validate(self):
        pass
