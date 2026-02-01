import logging
from logging.handlers import RotatingFileHandler
import os
import functools
import traceback
import time
import asyncio

# Ensure log directory exists
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)

# Logger name
logger = logging.getLogger("auth_logger")
logger.setLevel(logging.DEBUG)  # Capture all levels, control via handlers

# Formatter
formatter = logging.Formatter(
    fmt="%(asctime)s [%(levelname)s] [%(module)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

# Console Handler
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(formatter)

# Rotating File Handler
file_handler = RotatingFileHandler(
    filename=os.path.join(LOG_DIR, "auth.log"),
    maxBytes=5*1024*1024,  # 5 MB
    backupCount=3
)
file_handler.setLevel(logging.DEBUG)
file_handler.setFormatter(formatter)

# Add handlers to logger
logger.addHandler(console_handler)
logger.addHandler(file_handler)

def log_function(func):
    """
    Decorator that automatically logs:
    - Function start
    - Arguments
    - Return value
    - Errors with traceback
    - Execution time
    Works with both sync and async functions.
    """
    @functools.wraps(func)
    def sync_wrapper(*args, **kwargs):
        start_time = time.time()
        logger.info(f" {func.__name__}() called")
        logger.debug(f"Arguments: args={args}, kwargs={kwargs}")
        try:
            result = func(*args, **kwargs)
            duration = time.time() - start_time
            logger.info(f" {func.__name__}() completed in {duration:.3f}s")
            logger.debug(f"Return Value: {result}")
            return result
        except Exception as e:
            duration = time.time() - start_time
            logger.error(f" {func.__name__}() failed after {duration:.3f}s: {e}")
            logger.debug(traceback.format_exc())
            raise

    @functools.wraps(func)
    async def async_wrapper(*args, **kwargs):
        start_time = time.time()
        logger.info(f" async {func.__name__}() called")
        logger.debug(f"Arguments: args={args}, kwargs={kwargs}")
        try:
            result = await func(*args, **kwargs)
            duration = time.time() - start_time
            logger.info(f" async {func.__name__}() completed in {duration:.3f}s")
            logger.debug(f"Return Value: {result}")
            return result
        except Exception as e:
            duration = time.time() - start_time
            logger.error(f" async {func.__name__}() failed after {duration:.3f}s: {e}")
            logger.debug(traceback.format_exc())
            raise

    return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper
