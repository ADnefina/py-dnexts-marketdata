import random
import time
from typing import List, Optional
import pandas as pd
from downloaders.abs_downloader import AbsDownloader
from models.price_item import PriceItem
from services.pg_price_service import PgPriceService
from utils.convert_util import ConvertUtil
from utils.datetime_util import DatetimeUtil


class BaseDownloader(AbsDownloader):

    def __init__(self):

        #   初始化 PriceService
        self.priceService = PgPriceService()

        # 交易所名称
        self.exchange: str = None

        # 连接具体的交易所
        self.downloader = None
        self.defaultSince = None

    def start(self):
        pass

    def stop(self):
        pass

    def validate(self):
        pass

    #
    #   下载所有交易对的历史数据
    #
    #   @param symbol       交易对      "BTC/USDT"
    #   @param timeframe    K 线类型    "1d"
    #   @param since        开始时间    0
    #   @param limit        最大返回条数 1000
    #
    def fetch_all_symbols(self, symbol, timeframe="1d", since=0, limit=1000):
        all_ohlcv = []

        if 0 == since:
            priceObj = self.priceService.get_latest_price(
                symbol, self.exchange, timeframe
            )
            if priceObj:
                since = priceObj.timestamp
            else:
                since = self.defaultSince

        if 0 == since:
            raise RuntimeError("fetch_all_symbols :: invalid since")

        #   递归下载所有数据
        while True:
            try:
                ohlcv = self.fetch_symbols(symbol, timeframe, since, limit)
                if not ohlcv:
                    print("fetch_all_symbols :: ✅ download complete")
                    break

                #   print( f"ohlcv: {ohlcv}\n\n" )
                all_ohlcv.extend(ohlcv)

                #   更新新的开始时间
                since = ohlcv[-1][0]

                #   检查是否已经到了当前时间附近（加一个 buffer，比如一天）
                spanMs = DatetimeUtil.string_timeframe2milliseconds(timeframe)
                if since >= self.downloader.milliseconds() - spanMs:
                    print("fetch_all_symbols :: 🦄 Reached recent data, done.")
                    break

                #   避免 API 频率限制
                time.sleep(self.downloader.rateLimit / 1000)
                time.sleep(random.uniform(3, 9))

            except Exception as e:
                print(f"fetch_all_symbols :: ❌ exception {e}")

        #
        # self.save1d_to_csv(all_ohlcv)
        return all_ohlcv

    #
    #   下载遗失的数据
    #
    def fetch_all_missing(self, missing, symbol: str, timeframe: str):
        if not isinstance(missing, list) or 0 == len(missing):
            return
        if not DatetimeUtil.is_valid_timeframe(timeframe):
            return

        #   loop
        for dt in missing:
            if not isinstance(dt, int) or dt <= 0:
                continue

            #   下载遗失的数据
            since = ConvertUtil.to_int(dt, 0) * 1000
            since = DatetimeUtil.align_timestamp(timestamp=since, timeframe=timeframe)
            ohlcv = self.fetch_symbols(
                symbol=symbol, timeframe=timeframe, since=since, limit=1
            )
            print(
                f"🦄 fetch_all_missing fetch symbol={symbol},timeframe={timeframe},since={since} :: {ohlcv}"
            )

    #
    #   下载指定交易对的历史数据
    #
    def fetch_symbols(
        self, symbol, timeframe="1d", since=0, limit=1000
    ) -> Optional[List[list]]:

        if 0 == since:
            print("fetch_symbols :: invalid since")
            return None

        try:
            #   下载
            ohlcv = self.downloader.fetch_ohlcv(symbol, timeframe, since, limit)

            #   保存到数据库
            for ohlcv_item in ohlcv:
                priceItem = PriceItem(
                    symbol=symbol,
                    exchange=self.exchange,
                    timeframe=timeframe,
                    timestamp=ohlcv_item[0],
                    open=ohlcv_item[1],
                    high=ohlcv_item[2],
                    low=ohlcv_item[3],
                    close=ohlcv_item[4],
                    volume=ohlcv_item[5],
                )
                self.priceService.add_price(priceItem)
                priceDatetime = DatetimeUtil.format_timestamp(priceItem.timestamp)
                print(
                    f"[{ priceDatetime }] exchange: { self.exchange }, timestamp : { priceItem.timestamp }, timeframe : { priceItem.timeframe }, symbol : { priceItem.symbol }, open : { priceItem.open}, close : { priceItem.close }"
                )

            return ohlcv

        except Exception as e:
            print(f"fetch_symbols :: exception : {e}")
            return None

    #   保存数据到 CSV 文件
    def save1d_to_csv(self, all_ohlcv):

        # 转换时间戳为年月日格式
        for row in all_ohlcv:
            timestamp = row[0]
            row[0] = DatetimeUtil.format_timestamp(
                timestamp, "Asia/Shanghai", "%Y-%m-%d"
            )
            row.pop()

        #   转换为 DataFrame
        #   date,open,high,low,close
        # df = pd.DataFrame(all_ohlcv, columns=['date', 'open', 'high', 'low', 'close', 'volume'])
        df = pd.DataFrame(all_ohlcv, columns=["date", "open", "high", "low", "close"])
        # df["date"] = pd.to_datetime(df["date"], unit='ms')
        # df["date"] = DatetimeUtil.format_timestamp( df["date"], 'Asia/Shanghai', '%Y-%m-%d' )

        # 保存为 CSV
        df.to_csv("btc-usdt_1d.csv", index=False)
        print("✅ 数据下载完成，已保存为 btc-usdt_1d.csv")
