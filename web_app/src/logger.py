import sys
import logging

from web_app.src.config import Config

def get_logger() -> logging.Logger:
    logger = logging.getLogger("TEST_TASK_VIZOR")

    if logger.handlers:
        return logger

    logger.setLevel(Config.LOG_LEVEL.upper())

    formatter = logging.Formatter(
        fmt='[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s',
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)
    
    logger.addHandler(handler)
    logger.setLevel(Config.LOG_LEVEL.upper())

    return logger
