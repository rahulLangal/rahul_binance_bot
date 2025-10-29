import logging
from logging.handlers import RotatingFileHandler
import os

# Ensure the log file path is correct relative to the project root
log_file_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'bot.log')

def setup_logger():
    """Sets up a rotating file logger."""
    logger = logging.getLogger("BinanceBotLogger")
    logger.setLevel(logging.INFO)

    # Prevent duplicate handlers
    if logger.hasHandlers():
        logger.handlers.clear()

    # Create a rotating file handler
    handler = RotatingFileHandler(
        log_file_path,
        maxBytes=10*1024*1024,  # 10 MB
        backupCount=5
    )

    # Create a formatter and set it for the handler
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)

    # Add the handler to the logger
    logger.addHandler(handler)

    return logger

# Create a logger instance to be imported by other modules
log = setup_logger()