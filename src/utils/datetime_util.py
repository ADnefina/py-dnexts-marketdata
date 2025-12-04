from datetime import datetime, timezone
from typing import Any, List, Tuple, Union

import numpy as np
import pytz

from utils.type_util import TypeUtil


class DatetimeUtil:

    @staticmethod
    def is_valid_millisecond_timestamps(
        timestamps: Union[List[Any], Tuple[Any], np.ndarray],
    ) -> bool:
        #   支持 Tuple、np.ndarray
        if isinstance(timestamps, tuple):
            timestamps = list(timestamps)
        elif isinstance(timestamps, np.ndarray):
            timestamps = timestamps.tolist()

        if not isinstance(timestamps, list):
            return False
        return all(DatetimeUtil.is_valid_millisecond_timestamp(ts) for ts in timestamps)

    @staticmethod
    def is_valid_millisecond_timestamp(timestamp: Any) -> bool:
        try:
            # 判断类型
            if not TypeUtil.is_number(timestamp):
                return False

            # 转换 2010-01-01 为毫秒时间戳
            min_ts = int(datetime(2000, 1, 1).timestamp() * 1000)

            # 当前时间
            now = datetime.now()
            max_ts = int(now.timestamp() * 1000)  # 当前时间的毫秒时间戳

            # 判断范围
            if min_ts <= timestamp <= max_ts:
                return True
            else:
                return False
        except Exception:
            return False

    @staticmethod
    def is_valid_iso_datetime(s: str, fmt: str = "%Y-%m-%d %H:%M:%S") -> bool:
        """
        print(is_valid_iso_datetime("2021-11-15 00:00:00"))  # True
        print(is_valid_iso_datetime("2021/11/15 00:00:00"))  # False
        print(is_valid_iso_datetime("2021-11-15T00:00:00"))  # False
        """
        try:
            datetime.strptime(s, fmt)
            return True
        except ValueError:
            return False

    @staticmethod
    def format_timestamp(
        timestamp, timezone_str="Asia/Shanghai", fmt="%Y-%m-%d %H:%M:%S"
    ) -> str:
        #   判断是否是毫秒级时间戳（大于当前时间戳 * 10）
        if timestamp > 1e12:
            timestamp = timestamp / 1000

        #   创建 timezone-aware 的 UTC 时间
        dt_utc = datetime.fromtimestamp(timestamp, tz=timezone.utc)

        #   转换到指定时区
        target_timezone = pytz.timezone(timezone_str)
        dt_local = dt_utc.astimezone(target_timezone)

        #   格式化输出
        return dt_local.strftime(fmt)

    @staticmethod
    def format_utc_timestamp(timestamp, fmt="%Y-%m-%d %H:%M:%S") -> str:
        return DatetimeUtil.format_timestamp(
            timestamp=timestamp, timezone_str="UTC", fmt=fmt
        )

    @staticmethod
    def iso_to_timestamps(
        src_times: List[Union[str, datetime]],
        timezone_str="UTC",
        fmt="%Y-%m-%d %H:%M:%S",
        return_millisecond: bool = True,
    ) -> List[int]:
        if not isinstance(src_times, list):
            raise ValueError(
                f"DatetimeUtil.iso_to_timestamps :: invalid src_times={ src_times }"
            )

        timestamps = []
        for src_time in src_times:
            if not isinstance(src_time, str) and not isinstance(src_time, datetime):
                raise ValueError(
                    f"DatetimeUtil.iso_to_timestamps :: invalid src_times={ src_times }, src_time={ src_time }"
                )
            timestamps.append(
                DatetimeUtil.iso_to_timestamp(
                    src_time=src_time,
                    timezone_str=timezone_str,
                    fmt=fmt,
                    return_millisecond=return_millisecond,
                )
            )
        #
        return timestamps

    @staticmethod
    def iso_to_timestamp(
        src_time: Union[str, datetime],
        timezone_str="UTC",
        fmt="%Y-%m-%d %H:%M:%S",
        return_millisecond: bool = True,
    ) -> int:
        """
        Params
            timezone_str    - "UTC"             :  0区
                              "Asia/Shanghai"   : +8区
        Returns
            时间戳
            0 表示失败
        """
        try:
            # 把字符串解析成一个 naive datetime（没有时区信息的时间对象）
            # ⭐️ naive datetime，没有时区信息（tzinfo=None）
            # 例如："2021-11-15 00:00:00" → datetime(2021, 11, 15, 0, 0, 0)（没有 tzinfo）
            if isinstance(src_time, datetime):
                dt_object = src_time
            elif isinstance(src_time, str):
                dt_object = datetime.strptime(src_time, fmt)
            else:
                raise ValueError(
                    f"DatetimeUtil.iso_to_timestamp :: invalid src_time={ src_time }"
                )

            # 2. 创建时区
            # pytz.timezone("UTC")，pytz.timezone("Asia/Shanghai")
            tz = pytz.timezone(timezone_str)

            # 用 tz 给这个时间打上时区标签
            # dt_with_tz = tz.localize(dt_object) → 得到 2021-11-15 00:00:00+08:00
            # ⭐️ 2021-11-15 00:00:00 东八区，时间没有变
            dt_with_tz = tz.localize(dt_object)

            # datetime.timestamp() 返回的是 UTC 时间戳（即 1970-01-01 00:00:00 UTC 到目标时间的秒数）
            # ⭐️ 也就是说，不管你加了什么时区，它都会自动换算成 0区的绝对秒数
            # 这个结果与本地电脑的时区无关，在任何电脑上运行，得到的时间戳都是相同的。
            timestamp = int(
                dt_with_tz.timestamp()
            )  # 标记为东八区的 2021-11-15 00:00:00+08:00 的时间戳是 1636905600
            # 👉 1636905600 这个数，其实对应的 UTC 时间是：
            # 2021-11-14 16:00:00+00:00
            # 也就是被标记为东八区后，dt_with_tz（北京时间）比 UTC 快 8 个小时

            if return_millisecond:
                # 乘以 1000 转换为毫秒
                timestamp *= 1000

            #
            return timestamp

        except Exception:
            return 0
