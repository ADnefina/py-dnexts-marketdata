from downloaders.binance_futures_downloader import BinanceFuturesDownloader
from downloaders.binance_spot_downloader import BinanceSpotDownloader


def main():

    # 其他启动逻辑
    binance = BinanceFuturesDownloader()
    binance.start()

    # binance = BinanceSpotDownloader()
    # binance.start()

    # bitstamp = BitstampDownloader()
    # bitstamp.start()


if __name__ == "__main__":
    main()
