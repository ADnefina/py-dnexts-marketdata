from loguru import logger
import sys
import os

from utils.yml_config_util import YmlConfigUtil


#
#   自定义日志
#
class LogUtil:
    _isConfigured = False
    _logDir = "logs"
    _logLevel = "DEBUG"

    #
    #   配置 loguru，只运行一次
    #
    @staticmethod
    def _configure():
        if LogUtil._isConfigured:
            return

        # #   yml config
        LogUtil._logDir = YmlConfigUtil.load_string("log.dir", "logs")
        LogUtil._logLevel = YmlConfigUtil.load_string("log.level", "DEBUG")

        # 日志目录
        os.makedirs(LogUtil._logDir, exist_ok=True)

        # 清除默认 handler
        logger.remove()

        # 控制台日志
        logger.add(
            sys.stdout,
            level=LogUtil._logLevel,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        )

        # 文件日志（每天轮转，保留7天，压缩）
        logger.add(
            f"{LogUtil._logDir}/app_{{time:YYYY-MM-DD}}.log",
            rotation="00:00",
            retention="7 days",
            compression="zip",
            encoding="utf-8",
            level=LogUtil._logLevel,
        )  # 设置为 DEBUG，包含所有级别

        LogUtil._isConfigured = True

    #   TRACE
    #   数值：5
    #   非常详细的调试信息，比 DEBUG 更细粒度。通常用于跟踪程序的每一步
    @staticmethod
    def trace(msg, *args, **kwargs):
        LogUtil._configure()
        logger.trace(msg, *args, **kwargs)

    #   DEBUG
    #   数值：10
    #   调试信息，开发阶段使用，用于诊断问题
    @staticmethod
    def debug(msg, *args, **kwargs):
        LogUtil._configure()
        logger.debug(msg, *args, **kwargs)

    #   INFO
    #   数值：20
    #   一般运行时的普通日志信息，比如系统状态、操作完成等
    @staticmethod
    def info(msg, *args, **kwargs):
        LogUtil._configure()
        logger.info(msg, *args, **kwargs)

    #   SUCCESS
    #   数值：25
    #   特殊的级别，表示某些成功操作，介于 INFO 和 WARNING 之间
    @staticmethod
    def success(msg, *args, **kwargs):
        LogUtil._configure()
        logger.success(msg, *args, **kwargs)

    #   WARNING
    #   数值：30
    #   警告信息，表示潜在的问题，但程序仍能运行
    @staticmethod
    def warning(msg, *args, **kwargs):
        LogUtil._configure()
        logger.warning(msg, *args, **kwargs)

    #   ERROR
    #   数值：40
    #   错误信息，程序运行中出现的问题，可能影响某些功能
    @staticmethod
    def error(msg, *args, **kwargs):
        LogUtil._configure()
        logger.error(msg, *args, **kwargs)

    #   ERROR
    #   数值：40
    #   在 Loguru 中，exception 并不是一个日志级别（Level），而是一个日志方法（Method），
    #   它内部实际上是使用了 ERROR 级别进行日志记录的，并自动附加当前的异常堆栈信息（例如：在 except 块中调用）
    @staticmethod
    def exception(msg, *args, **kwargs):
        """用于 try...except 中自动记录堆栈"""
        LogUtil._configure()
        logger.exception(msg, *args, **kwargs)

    #   CRITICAL
    #   数值：50
    #   严重错误，通常导致程序中断或需要立即处理的问题。
    @staticmethod
    def critical(msg, *args, **kwargs):
        LogUtil._configure()
        logger.critical(msg, *args, **kwargs)
