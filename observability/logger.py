import logging
import sys
import io


def setup_logging():
    """配置日志系统"""
    try:
        from config.settings import get_settings
        settings = get_settings()
        log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    except Exception:
        # Keep logger usable in minimal environments (e.g. unit tests without full deps).
        log_level = logging.INFO

    log_format = "%(asctime)s - [%(thread)d] - %(name)s - %(levelname)s - %(message)s"

    # 配置stdout处理编码错误
    if hasattr(sys.stdout, 'buffer'):
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

    logging.basicConfig(
        level=log_level,
        format=log_format,
        handlers=[
            logging.StreamHandler(sys.stdout)
        ]
    )

    # 设置第三方库日志级别
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """获取logger实例"""
    return logging.getLogger(name)
