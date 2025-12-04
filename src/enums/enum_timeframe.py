from enum import Enum
from typing import Optional


#
#   定义 Timeframe 枚举值
#
class EnumTimeframe(str, Enum):
    one_minutes = "1m"
    five_minutes = "5m"
    fifteen_minutes = "15m"
    thirty_minutes = "30m"
    one_hour = "1h"
    four_hours = "4h"
    one_day = "1d"
    one_week = "1w"
    one_month = "1n"
    one_year = "1y"


#
#   转为数组（保持定义顺序）
#   [ "1m", "5m", "15m", "30m", "1h", "4h", "1d", "1w", "1n", "1y"]
#
TIMEFRAME_VALUES = [item.value for item in EnumTimeframe]

#
#   测试使用的 timeframe 数组
#
TIMEFRAME_TEST_VALUES = [
    EnumTimeframe.one_week,
    EnumTimeframe.one_day,
    EnumTimeframe.four_hours,
    EnumTimeframe.one_hour,
]

#
#   timedelta map
#
TIMEFRAME_SECOND_MAP = {
    EnumTimeframe.one_minutes: 60,
    EnumTimeframe.five_minutes: 5 * 60,
    EnumTimeframe.fifteen_minutes: 15 * 60,
    EnumTimeframe.thirty_minutes: 30 * 60,
    EnumTimeframe.one_hour: 60 * 60,
    EnumTimeframe.four_hours: 4 * 60 * 60,
    EnumTimeframe.one_day: 24 * 60 * 60,
    EnumTimeframe.one_week: 7 * 24 * 60 * 60,
    EnumTimeframe.one_month: 30 * 24 * 60 * 60,
    EnumTimeframe.one_year: 365 * 24 * 60 * 60,
}

#
#   window size map
#
DEFAULT_TIMEFRAME_WINDOW_SIZE_MAP = {
    EnumTimeframe.one_minutes: (
        300,
        600,
    ),  #   1分钟：数小时 ～ 半天，高频波浪，波动剧烈，需较复杂规则支持判断
    EnumTimeframe.five_minutes: (
        300,
        600,
    ),  #   5分钟：数小时 ～ 半天，高频波浪，波动剧烈，需较复杂规则支持判断
    EnumTimeframe.fifteen_minutes: (
        200,
        300,
    ),  #   15分钟：1 ～ 2天，适合日内交易者识别较小级别波浪
    EnumTimeframe.thirty_minutes: (
        150,
        250,
    ),  #   30分钟：2 ～ 4天，高频波浪结构的主要特征判断
    EnumTimeframe.one_hour: (
        100,
        180,
    ),  #   1小时：4天 ～ 7天，短线交易判断主要推动浪走势
    EnumTimeframe.four_hours: (
        80,
        140,
    ),  #   4小时：2周 ～ 3周，中短线操作常用，适合 swing 交易策略
    EnumTimeframe.one_day: (50, 90),  #    1天：约2 ～ 4个月，常用于交易级别的五浪分析
    EnumTimeframe.one_week: (
        18,
        46,
    ),  #    1周：约半年 ～ 10个月，中长期推动浪，识别趋势启动和终结
    EnumTimeframe.one_month: (
        12,
        24,
    ),  #   1月：约 1 ～ 2 年，超长期波浪结构，适合宏观判断牛熊周期
}


#
def is_valid_enum_timeframe(value: str) -> bool:
    try:
        EnumTimeframe(value)
        return True
    except ValueError:
        return False


def to_enum_timeframe(value: str | EnumTimeframe) -> Optional[EnumTimeframe]:
    try:
        if isinstance(value, EnumTimeframe):
            return value
        return EnumTimeframe(value)
    except Exception:
        return None


def get_enum_timeframe_value(value: str | EnumTimeframe) -> Optional[str]:
    if isinstance(value, EnumTimeframe):
        return value.value
    elif isinstance(value, str):
        return value
    return None
