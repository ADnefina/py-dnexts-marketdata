import os
import yaml
from utils.convert_util import ConvertUtil
import pydash as _


class YmlConfigUtil:

    @staticmethod
    def load_string(keyPath: str = None, defaultVal: str = None) -> str | None:
        try:
            data = YmlConfigUtil.load()
            value = YmlConfigUtil.__get_nested_value(data, keyPath, defaultVal)
            return ConvertUtil.to_string(value, defaultVal)
        except Exception as _e:
            return defaultVal

    @staticmethod
    def load_int(keyPath: str = None, defaultVal: int = 0) -> int:
        try:
            data = YmlConfigUtil.load()
            value = YmlConfigUtil.__get_nested_value(data, keyPath, defaultVal)
            return ConvertUtil.to_int(value, defaultVal)
        except Exception as _e:
            return defaultVal

    @staticmethod
    def load_bool(keyPath: str = None, defaultVal: bool = False) -> bool:
        try:
            data = YmlConfigUtil.load()
            value = YmlConfigUtil.__get_nested_value(data, keyPath, defaultVal)
            return ConvertUtil.to_bool(value, defaultVal)
        except Exception as _e:
            return defaultVal

    @staticmethod
    def load_object(keyPath: str = None, defaultVal: any = None) -> any:
        try:
            data = YmlConfigUtil.load()
            return YmlConfigUtil.__get_nested_value(data, keyPath, defaultVal)
        except Exception as _e:
            return defaultVal

    @staticmethod
    def load() -> any:
        filePath: str = ".yml"
        if not os.path.exists(filePath):
            raise FileNotFoundError(
                f"YmlConfigUtil.loadYml :: .yml Config file not found: {filePath}"
            )

        try:
            with open(filePath, "r", encoding="utf-8") as file:
                return yaml.safe_load(file)
        except Exception as e:
            raise RuntimeError(
                f"YmlConfigUtil.loadYml :: failed to load YAML config file: {filePath}, error: {e}"
            )

        return None

    #
    #   @param ymlData: 字典数据
    #   @param keyPath: 键路径（支持嵌套键，如 'app.name'）
    #
    @staticmethod
    def __get_nested_value(ymlData: any, keyPath: str, default=None) -> any:
        if not isinstance(ymlData, dict):
            return default
        if not _.is_string(keyPath) or _.is_empty(keyPath):
            return ymlData

        try:
            for key in keyPath.split("."):
                if key not in ymlData:
                    return default
                ymlData = ymlData[key]
            return ymlData
        except (KeyError, TypeError):
            return default
