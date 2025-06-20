import math
import re


class ConvertUtil:

    @staticmethod
    def to_string(value: any, defaultVal: str = "") -> str:
        try:
            return str(value)
        except Exception:
            return defaultVal

    @staticmethod
    def to_float(value, default=math.nan) -> float:
        """
        尝试将任意值转换为 float。
        清除多余空格、货币符号等，如果转换失败返回默认值。
        """
        if isinstance(value, str):
            value = value.strip()
            value = re.sub(r"[^\d\.\-]", "", value)  # 只保留数字、小数点、负号

        try:
            return float(value)
        except (ValueError, TypeError):
            return default

    @staticmethod
    def to_int(value, default=0) -> int:
        """
        尝试将任意值转换为 int。
        清除多余空格、货币符号等，如果转换失败返回默认值。
        """
        if isinstance(value, str):
            value = value.strip()
            value = re.sub(r"[^\d\.\-]", "", value)

        try:
            return int(float(value))  # 先转成 float 再转 int（处理 '100.5'）
        except (ValueError, TypeError):
            return default

    @staticmethod
    def to_bool(value, default=False) -> bool:
        """
        将各种值转换为布尔值。
        支持字符串、数字、None 等，默认值可设定。
        """
        if isinstance(value, bool):
            return value

        if isinstance(value, (int, float)):
            return value != 0

        if isinstance(value, str):
            value = value.strip().lower()
            if value in {"true", "yes", "y", "1", "on"}:
                return True
            elif value in {"false", "no", "n", "0", "off", ""}:
                return False

        return default  # 对于无法识别的情况
