from typing import List, Optional, Tuple

import re
import pydash as _

from enums.enum_timeframe import TIMEFRAME_VALUES
from utils.log_util import LogUtil


class TimeframeUtil:

    #   所有实例共享数据
    _timeframe_window_size_map = None

    #
    #   是否是有效的 timeframe，例如：'1d', '4h', '30m', '1w', '1m'
    #
    @staticmethod
    def is_valid_timeframe(timeframe: str) -> bool:
        value, unit = TimeframeUtil.parse_timeframe(timeframe)
        return value is not None and unit is not None

    #
    #   获取 timeframe 子孙结构列表
    #   30m - 30分钟
    #   1n  - 一个月，等于常规的 1M
    #   1y  - 一个年
    #
    @staticmethod
    def get_timeframe_descendants() -> List[str]:
        return TIMEFRAME_VALUES

    @staticmethod
    def is_min_timeframe(timeframe: str) -> bool:
        if not TimeframeUtil.is_valid_timeframe(timeframe):
            return False

        timeframe = timeframe.strip().lower()
        return timeframe == TimeframeUtil.get_timeframe_descendants()[0]

    #
    #   检查是否是支持的 timeframe
    #
    @staticmethod
    def is_supported_timeframe(timeframe: str) -> bool:
        if not TimeframeUtil.is_valid_timeframe(timeframe):
            return False

        timeframe = timeframe.strip().lower()
        return timeframe in TimeframeUtil.get_timeframe_descendants()

    #
    #   查找父级 timeframe
    #
    @staticmethod
    def get_parent_timeframe(timeframe: str) -> Optional[str]:
        if not TimeframeUtil.is_valid_timeframe(timeframe):
            return None

        #   ["5m", "15m", "30m", "1h", "4h", "1d", "1w", "1n", "1y"]
        tfList = TimeframeUtil.get_timeframe_descendants()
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
        if not TimeframeUtil.is_valid_timeframe(timeframe):
            return None

        #   ["5m", "15m", "30m", "1h", "4h", "1d", "1w", "1n", "1y"]
        tfList = TimeframeUtil.get_timeframe_descendants()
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
            "y": 365 * 24 * 60 * 60 * 1000,  # 近似一年为365天
        }

    #
    #   检测是否是有效的时间单位
    #
    def is_valid_time_unit(unit: str) -> bool:
        return unit in TimeframeUtil.get_time_units()

    #
    #   解析 timeframe
    #
    def parse_timeframe(timeframe: str) -> Tuple[Optional[int], Optional[str]]:
        if not isinstance(timeframe, str):
            return None, None
        match = re.fullmatch(r"(\d+)([a-zA-Z]+)", timeframe)
        if not match:
            LogUtil.debug(
                f"DatetimeUtil.parse_timeframe :: invalid time format ({timeframe})"
            )
            return None, None

        value, unit = match.groups()
        value = int(value)
        if not TimeframeUtil.is_valid_time_unit(unit):
            LogUtil.debug(
                f"DatetimeUtil.parse_timeframe :: not supported time unit={unit}, value={value}"
            )
            return None, None

        return value, unit

    #
    #   将类似 '1d', '4h', '30m', '1w', '1m' 等时间字符串转换为毫秒数
    #   支持单位：s, m, h, d
    #
    #   e.g.:
    #   print(DatetimeUtil.timeframe2milliseconds("1d"))  # 86400000
    #   print(DatetimeUtil.timeframe2milliseconds("4h"))  # 14400000
    #   print(DatetimeUtil.timeframe2milliseconds("30m")) # 1800000
    #
    @staticmethod
    def timeframe2milliseconds(timeframe: str) -> Optional[int]:

        value, unit = TimeframeUtil.parse_timeframe(timeframe)
        if value is None or unit is None:
            return None

        timeUnits = TimeframeUtil.get_time_units()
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
        if not TimeframeUtil.is_valid_timeframe(timeframe):
            return timestamp

        timeframeMs = TimeframeUtil.timeframe2milliseconds(timeframe)
        if not timeframeMs:
            return timestamp

        return int((timestamp // timeframeMs) * timeframeMs)
