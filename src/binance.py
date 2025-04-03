import random
import ccxt
import pandas as pd
import time

from db.SqliteMgr import SqliteMgr


db = SqliteMgr( 'binance.sqlite3' )


# 连接 Binance
binance = ccxt.binance(
    {
        'timeout': 30000,  # 30秒超时
    }
)

# 设定参数
symbol = "BTC/USDT"
timeframe = '1d'  # 5分钟K线
since = binance.parse8601("2017-01-01T00:00:00Z")  # 获取数据的开始时间
limit = 1000  # Binance 每次最多返回 1000 条数据
all_ohlcv = []

print(ccxt.exchanges)

# 递归下载所有数据
while True:
    ohlcv = binance.fetch_ohlcv(symbol, timeframe, since, limit)
    if not ohlcv:
        break
    print(f"ohlcv: {ohlcv}\n\n" )
    all_ohlcv.extend(ohlcv)
    since = ohlcv[-1][0]  # 更新开始时间
    time.sleep(binance.rateLimit / 1000)  # 避免 API 频率限制
    time.sleep(random.uniform(3, 9))  # 随机等待几秒


# 转换为 DataFrame
df = pd.DataFrame(all_ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
df["timestamp"] = pd.to_datetime(df["timestamp"], unit='ms')

# 保存为 CSV
df.to_csv("binance_btc_historical_data.csv", index=False)

print("数据下载完成，已保存为 binance_btc_historical_data.csv")
