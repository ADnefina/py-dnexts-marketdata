from database import init_db
from downloaders.binance_downloader import BinanceDownloader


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
