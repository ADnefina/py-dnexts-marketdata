from datetime import datetime

import pytz


class DatetimeUtil:

    @staticmethod
    def formatTimestamp( timestamp, timezone = 'Asia/Shanghai', fmt = '%Y-%m-%d %H:%M:%S' ):
        #   判断是否是毫秒级时间戳（大于当前时间戳 * 10）
        if timestamp > 1e12:
            timestamp = timestamp / 1000

        #   创建 datetime 对象（UTC）
        dtUtc = datetime.utcfromtimestamp( timestamp ).replace( tzinfo = pytz.utc )

        #   转换到东八区（中国时间）
        dtObject = dtUtc.astimezone( pytz.timezone( timezone ) )

        #   格式化输出
        formatted = dtObject.strftime( fmt )

        return formatted
