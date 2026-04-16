import random
import time
from typing import List, Optional
import pandas as pd
from downloaders.abs_downloader import AbsDownloader
from models.price_item import PriceItem
from services.pg_price_service import PgPriceService
from utils.convert_util import ConvertUtil
from utils.datetime_util import DatetimeUtil
from utils.timeframe_util import TimeframeUtil


class BaseDownloader(AbsDownloader):

    def __init__(self):

        #   初始化 PriceService
        self.priceService = PgPriceService()

        # 交易所名称
        self.exchange: str = None

        # 连接具体的交易所
        self.downloader = None
        self.default_since = None

    def get_rate_limit(self) -> int:
        pass

    def start(self):
        pass

    def stop(self):
        pass

    def validate(self):
        pass

    def fetch_klines(self, pair: str, timeframe: str, since: int, limit: int):
        pass

    #
    #   下载所有交易对的历史数据
    #
    #   @param pair       交易对      "BTC/USDT"
    #   @param timeframe    K 线类型    "1d"
    #   @param since        开始时间    0
    #   @param limit        最大返回条数 1000
    #
    def fetch_all_pairs(self, pair, timeframe="1d", since=0, limit=1000):
        all_ohlcv = []

        if 0 == since:
            priceObj = self.priceService.get_latest_price(
                pair, self.exchange, timeframe
            )
            if priceObj:
                since = priceObj.timestamp
            else:
                since = self.default_since

        if 0 == since:
            raise RuntimeError("fetch_all_pairs :: invalid since")

        #   递归下载所有数据
        while True:
            try:
                ohlcv_list: List[PriceItem] = self.fetch_pairs(
                    pair, timeframe, since, limit
                )
                if ohlcv_list is None:
                    print("fetch_all_pairs :: ❌ download failed")
                    break

                if len(ohlcv_list) == 0:
                    print("fetch_all_pairs :: ✅ download complete")
                    break

                #   print( f"ohlcv: {ohlcv}\n\n" )
                all_ohlcv.extend(ohlcv_list)

                #   检查是否已经到了当前时间附近（加一个 buffer，比如一天）
                spanMs = TimeframeUtil.timeframe2milliseconds(timeframe=timeframe)

                #   更新新的开始时间
                if len(ohlcv_list) >= 2:
                    since = ohlcv_list[-2].timestamp
                    spanMs = spanMs * 2
                else:
                    since = ohlcv_list[-1].timestamp

                #   当前时间的毫秒时间戳
                now_milliseconds = int(time.time() * 1000)

                if since >= now_milliseconds - spanMs:
                    print("fetch_all_pairs :: 🦄 Reached recent data, done.")
                    break

                #   避免 API 频率限制
                sleep_second = self.get_rate_limit() / 1000
                time.sleep(sleep_second)
                time.sleep(random.uniform(3, 9))

            except Exception as e:
                print(f"fetch_all_pairs :: ❌ exception {e}")

        #
        # self.save1d_to_csv(all_ohlcv)
        return all_ohlcv

    #
    #   下载遗失的数据
    #
    def fetch_all_missing(self, missing, pair: str, timeframe: str):
        if not isinstance(missing, list) or 0 == len(missing):
            return
        if not TimeframeUtil.is_valid_timeframe(timeframe):
            return

        #   loop
        for dt in missing:
            if not isinstance(dt, int) or dt <= 0:
                continue

            #   下载遗失的数据
            since = ConvertUtil.to_int(dt, 0) * 1000
            since = TimeframeUtil.align_timestamp(timestamp=since, timeframe=timeframe)
            ohlcv = self.fetch_pairs(
                pair=pair, timeframe=timeframe, since=since, limit=1
            )
            print(
                f"🦄 fetch_all_missing fetch pair={pair},timeframe={timeframe},since={since} :: {ohlcv}"
            )

    #
    #   下载指定交易对的历史数据
    #
    def fetch_pairs(
        self, pair, timeframe="1d", since=0, limit=1000
    ) -> Optional[List[PriceItem]]:

        if 0 == since:
            print("fetch_pairs :: invalid since")
            return None

        try:
            #   下载
            ohlcv_list: List[PriceItem] = self.fetch_klines(
                pair=pair,
                timeframe=timeframe,
                since=since,
                limit=limit,
            )
            if ohlcv_list:
                #   保存到数据库
                for ohlcv_item in ohlcv_list:
                    self.priceService.add_price(price=ohlcv_item)
                    priceDatetime = DatetimeUtil.format_timestamp(ohlcv_item.timestamp)
                    print(
                        f"[{ priceDatetime }] "
                        f"exchange: { self.exchange }, timestamp : { ohlcv_item.timestamp }, timeframe : { ohlcv_item.timeframe }, pair : { ohlcv_item.pair }, "
                        f"open : { ohlcv_item.open }, high : { ohlcv_item.high }, low : { ohlcv_item.low }, close : { ohlcv_item.close }, "
                        f"volume : { ohlcv_item.volume }"
                    )

            return ohlcv_list

        except Exception as e:
            print(f"fetch_pairs :: exception : {e}")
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
