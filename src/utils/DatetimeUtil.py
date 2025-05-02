from datetime import datetime

import pytz
import re


class DatetimeUtil:

    @staticmethod
    def formatTimestamp(timestamp, timezone="Asia/Shanghai", fmt="%Y-%m-%d %H:%M:%S"):
        #   判断是否是毫秒级时间戳（大于当前时间戳 * 10）
        if timestamp > 1e12:
            timestamp = timestamp / 1000

        #   创建 datetime 对象（UTC）
        dtUtc = datetime.utcfromtimestamp(timestamp).replace(tzinfo=pytz.utc)

        #   转换到东八区（中国时间）
        dtObject = dtUtc.astimezone(pytz.timezone(timezone))

        #   格式化输出
        formatted = dtObject.strftime(fmt)

        return formatted

    #
    #   是否是有效的 timeframe，例如：'1D', '4h', '30m', '1W', '1M'
    #
    @staticmethod
    def isValidTimeframe(timeframe: str):
        ms = DatetimeUtil.stringTimeToMilliseconds(timeframe)
        return ms > 0

    #
    #   将类似 '1D', '4h', '30m', '1W', '1M' 等时间字符串转换为毫秒数
    #   支持单位：s, m, h, d
    #
    #   e.g.:
    #   print(DatetimeUtil.stringTimeToMilliseconds("1D"))  # 86400000
    #   print(DatetimeUtil.stringTimeToMilliseconds("4h"))  # 14400000
    #   print(DatetimeUtil.stringTimeToMilliseconds("30m")) # 1800000
    #
    @staticmethod
    def stringTimeToMilliseconds(timeframe: str):
        timeUnits = {
            "s": 1000,
            "m": 60 * 1000,
            "h": 60 * 60 * 1000,
            "H": 60 * 60 * 1000,
            "d": 24 * 60 * 60 * 1000,
            "D": 24 * 60 * 60 * 1000,
            # "W": 7 * 24 * 60 * 60 * 1000,
            # "M": 30 * 24 * 60 * 60 * 1000,  # 近似一个月为30天
        }

        match = re.fullmatch(r"(\d+)([a-zA-Z]+)", timeframe)
        if not match:
            raise ValueError(
                f"DatetimeUtil.stringTimeToMilliseconds :: invalid time format ({timeframe})"
            )

        value, unit = match.groups()
        value = int(value)
        if unit not in timeUnits:
            raise ValueError(
                f"DatetimeUtil.stringTimeToMilliseconds :: not supported time unit ({unit})"
            )

        return value * timeUnits[unit]
