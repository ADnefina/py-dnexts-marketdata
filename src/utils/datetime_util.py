from datetime import datetime
from typing import List, Optional, Tuple

import pytz
import re
import pydash as _

from utils.log_util import LogUtil


class DatetimeUtil:

    @staticmethod
    def format_timestamp(
        timestamp, timezone="Asia/Shanghai", fmt="%Y-%m-%d %H:%M:%S"
    ) -> str:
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
    def is_valid_timeframe(timeframe: str) -> bool:
        return DatetimeUtil.parse_timeframe(timeframe) is not None

    #
    #   获取 timeframe 子孙结构列表
    #   30m - 30分钟
    #   1n  - 一个月，等于常规的 1M
    #   1y  - 一个年
    #
    @staticmethod
    def get_timeframe_descendants() -> List[str]:
        # return ["5m", "15m", "30m", "1h", "4h", "1d", "1w", "1n", "1y"]
        return ["30m", "1h", "4h", "1d", "1w", "1n", "1y"]

    @staticmethod
    def is_min_timeframe(timeframe: str) -> bool:
        if not DatetimeUtil.is_valid_timeframe(timeframe):
            return False

        timeframe = timeframe.strip().lower()
        return timeframe == DatetimeUtil.get_timeframe_descendants()[0]

    #
    #   检查是否是支持的 timeframe
    #
    @staticmethod
    def is_supported_timeframe(timeframe: str) -> bool:
        if not DatetimeUtil.is_valid_timeframe(timeframe):
            return False

        timeframe = timeframe.strip().lower()
        return timeframe in DatetimeUtil.get_timeframe_descendants()

    #
    #
    #
    @staticmethod
    def get_timeframe_window_size(timeframe: str) -> Tuple[int, int]:
        """
        根据 timeframe 获取窗口尺寸

        Returns:
            Tuple[int, int]: 返回一个包含两个整数的元组，
            第一个是 min，第二个是 max
        """
        if not DatetimeUtil.is_supported_timeframe(timeframe):
            return (0, 0)

        windowSizeDict = {
            "1m": (
                300,
                600,
            ),  #   数小时 ～ 半天，高频波浪，波动剧烈，需较复杂规则支持判断
            "15m": (200, 300),  #   1 ～ 2天，适合日内交易者识别较小级别波浪
            "30m": (150, 250),  #   2 ～ 4天，高频波浪结构的主要特征判断
            "1h": (100, 180),  #   4天 ～ 7天，短线交易判断主要推动浪走势
            "4h": (80, 120),  #   2周 ～ 3周，中短线操作常用，适合 swing 交易策略
            "1d": (50, 80),  #    约2 ～ 4个月，常用于交易级别的五浪分析
            "1w": (20, 40),  #    约半年 ～ 10个月，中长期推动浪，识别趋势启动和终结
            "1n": (10, 20),  # 约 1 ～ 2 年，超长期波浪结构，适合宏观判断牛熊周期
        }

        timeframe = timeframe.strip().lower()
        if timeframe in windowSizeDict:
            return windowSizeDict[timeframe]

        return (0, 0)

    #
    #   查找父级 timeframe
    #
    @staticmethod
    def get_parent_timeframe(timeframe: str) -> Optional[str]:
        if not DatetimeUtil.is_valid_timeframe(timeframe):
            return None

        #   ["5m", "15m", "30m", "1h", "4h", "1d", "1w", "1n", "1y"]
        tfList = DatetimeUtil.get_timeframe_descendants()
        timeframe = timeframe.strip().lower()
        try:
            tf_list_len = len(tfList)
            index = tfList.index(timeframe)
            if index >= tf_list_len - 1:
                #   已经是最后一个，无 parent
                return None
            elif index >= 0:
                return tfList[index + 1]
            else:
                return None
        except ValueError:
            return None

    #
    #   查找子级 timeframe
    #
    @staticmethod
    def get_child_timeframe(timeframe: str) -> Optional[str]:
        if not DatetimeUtil.is_valid_timeframe(timeframe):
            return None

        #   ["5m", "15m", "30m", "1h", "4h", "1d", "1w", "1n", "1y"]
        tfList = DatetimeUtil.get_timeframe_descendants()
        timeframe = timeframe.strip().lower()
        try:
            tf_list_len = len(tfList)
            index = tfList.index(timeframe)
            if index <= 0:
                #   已经是最小，无 child
                return None
            elif index < tf_list_len - 1:
                #   返回小一个 index 的值，即 child
                return tfList[index - 1]
            else:
                return None
        except ValueError:
            return None

    #
    #   获取时间单位
    #
    @staticmethod
    def get_time_units() -> dict:
        return {
            "s": 1000,
            "m": 60 * 1000,
            "h": 60 * 60 * 1000,
            "H": 60 * 60 * 1000,
            "d": 24 * 60 * 60 * 1000,
            "D": 24 * 60 * 60 * 1000,
            "W": 7 * 24 * 60 * 60 * 1000,
            "w": 7 * 24 * 60 * 60 * 1000,
            "M": 30 * 24 * 60 * 60 * 1000,  # 近似一个月为30天
            "n": 30 * 24 * 60 * 60 * 1000,  # 近似一个月为30天
        }

    #
    #   检测是否是有效的时间单位
    #
    def is_valid_time_unit(unit: str) -> bool:
        return unit in DatetimeUtil.get_time_units()

    #
    #   解析 timeframe
    #
    def parse_timeframe(timeframe: str) -> Optional[Tuple[int, str]]:
        match = re.fullmatch(r"(\d+)([a-zA-Z]+)", timeframe)
        if not match:
            LogUtil.debug(
                f"DatetimeUtil.parse_timeframe :: invalid time format ({timeframe})"
            )
            return None

        value, unit = match.groups()
        value = int(value)
        if not DatetimeUtil.is_valid_time_unit(unit):
            LogUtil.debug(
                f"DatetimeUtil.parse_timeframe :: not supported time unit ({unit})"
            )
            return None

        return value, unit

    #
    #   将类似 '1D', '4h', '30m', '1W', '1M' 等时间字符串转换为毫秒数
    #   支持单位：s, m, h, d
    #
    #   e.g.:
    #   print(DatetimeUtil.string_time2milliseconds("1D"))  # 86400000
    #   print(DatetimeUtil.string_time2milliseconds("4h"))  # 14400000
    #   print(DatetimeUtil.string_time2milliseconds("30m")) # 1800000
    #
    @staticmethod
    def string_timeframe2milliseconds(timeframe: str) -> Optional[int]:

        parsed = DatetimeUtil.parse_timeframe(timeframe)
        if parsed is None:
            return None

        value, unit = parsed
        timeUnits = DatetimeUtil.get_time_units()
        return value * timeUnits[unit]

    #
    #   时间对其：
    #   剥离掉余数，保留当前 timeframe 的整数倍
    #
    @staticmethod
    def align_timestamp(timestamp: int, timeframe: str) -> int:
        if not _.is_number(timestamp):
            raise ValueError(
                f"DatetimeUtil.alignTimestamp :: invalid timestamp : {timestamp}"
            )
        if not DatetimeUtil.is_valid_timeframe(timeframe):
            return timestamp

        timeframeMs = DatetimeUtil.string_timeframe2milliseconds(timeframe)
        if not timeframeMs:
            return timestamp

        return int((timestamp // timeframeMs) * timeframeMs)
