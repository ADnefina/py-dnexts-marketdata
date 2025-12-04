import numpy as np


class TypeUtil:

    __number_types = (int, float, complex, np.number)
    __int_types = (int, np.integer)
    __float_types = (float, np.floating)

    @staticmethod
    def is_number(value):
        """
        判断是否是任意数字类型（包括 int、float、complex、np.number 等），不包含 bool
        """
        return isinstance(value, TypeUtil.__number_types) and not isinstance(
            value, bool
        )

    @staticmethod
    def is_int(value):
        """
        判断是否是整数类型（包括 int、np.int32、np.int64 等），不包含浮点数和 bool
        """
        return isinstance(value, TypeUtil.__int_types) and not isinstance(value, bool)

    @staticmethod
    def is_float(value):
        """
        判断是否是浮点数类型（包括 float、np.float32、np.float64 等）
        """
        return isinstance(value, TypeUtil.__float_types) and not isinstance(
            value, TypeUtil.__int_types
        )

    #
    #   是否是字符串
    #
    @staticmethod
    def is_str(value) -> bool:
        return isinstance(value, str)

    #
    #   是否是非空字符串
    #
    @staticmethod
    def is_non_empty_str(value, strip_spaces: bool = True) -> bool:
        if not isinstance(value, str):
            return False
        if strip_spaces:
            return bool(value.strip())  # 去掉前后空格再判断
        return bool(value)  # 直接判断
