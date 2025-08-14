from datetime import datetime

import pandas as pd
from database import init_db
from downloaders.binance_downloader import BinanceDownloader
from downloaders.bitstamp_downloader import BitstampDownloader


def main():
    # 初始化数据库，创建所有表
    init_db()
    print("Database initialized!")

    # 其他启动逻辑
    binance = BinanceDownloader()
    binance.start()

    # bitstamp = BitstampDownloader()
    # bitstamp.start()


if __name__ == "__main__":
    main()
