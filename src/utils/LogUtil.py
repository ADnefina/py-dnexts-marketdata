from loguru import logger
import sys
import os


#
#   自定义日志
#
class LogUtil:
    _isConfigured = False

    #
    #   配置 loguru，只运行一次
    #
    @staticmethod
    def _configure():
        if LogUtil._isConfigured:
            return

        # 日志目录
        log_dir = "logs"
        os.makedirs(log_dir, exist_ok=True)

        # 清除默认 handler
        logger.remove()

        # 控制台日志
        logger.add(
            sys.stdout,
            level="DEBUG",
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        )

        # 文件日志（每天轮转，保留7天，压缩）
        logger.add(
            f"{log_dir}/app_{{time:YYYY-MM-DD}}.log",
            rotation="00:00",
            retention="7 days",
            compression="zip",
            encoding="utf-8",
            level="DEBUG",
        )  # 设置为 DEBUG，包含所有级别

        LogUtil._isConfigured = True

    @staticmethod
    def debug(msg, *args, **kwargs):
        LogUtil._configure()
        logger.debug(msg, *args, **kwargs)

    @staticmethod
    def info(msg, *args, **kwargs):
        LogUtil._configure()
        logger.info(msg, *args, **kwargs)

    @staticmethod
    def warning(msg, *args, **kwargs):
        LogUtil._configure()
        logger.warning(msg, *args, **kwargs)

    @staticmethod
    def error(msg, *args, **kwargs):
        LogUtil._configure()
        logger.error(msg, *args, **kwargs)

    @staticmethod
    def exception(msg, *args, **kwargs):
        """用于 try...except 中自动记录堆栈"""
        LogUtil._configure()
        logger.exception(msg, *args, **kwargs)

    @staticmethod
    def success(msg, *args, **kwargs):
        LogUtil._configure()
        logger.success(msg, *args, **kwargs)
