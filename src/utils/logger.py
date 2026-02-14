import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

# Get the project root directory
project_root = Path(__file__).resolve().parent.parent.parent

# Configure the logger
log_file_path = Path(project_root, 'logs', "domain_manager.log")
log_file_path.parent.mkdir(parents=True, exist_ok=True)


# Define a custom filter class
class SubdomainActionFilter(logging.Filter):
    def filter(self, record):
        if "subdomain_manager" in record.filename and "subdomain" in record.funcName:
            return True
        return "main" in record.filename


# Color codes
class ColoredFormatter(logging.Formatter):
    grey = "\x1b[38;20m"
    blue = "\x1b[34;20m"
    yellow = "\x1b[33;20m"
    red = "\x1b[31;20m"
    bold_red = "\x1b[31;1m"
    reset = "\x1b[0m"

    FORMATS = {
        logging.DEBUG: grey,
        logging.INFO: blue,
        logging.WARNING: yellow,
        logging.ERROR: red,
        logging.CRITICAL: bold_red
    }

    def format(self, record):
        log_fmt = f'{self.FORMATS.get(record.levelno)}[%(asctime)s][%(name)s][%(levelname)s][%(filename)s:%(lineno)d][%(funcName)s] %(message)s{self.reset}'
        formatter = logging.Formatter(log_fmt)
        return formatter.format(record)


# Set up logging configuration
console_handler = logging.StreamHandler()
console_handler.setFormatter(ColoredFormatter())

file_handler = RotatingFileHandler(
    filename=log_file_path,
    maxBytes=int(1e9),
    backupCount=8
)
file_handler.setFormatter(logging.Formatter(
    '[%(asctime)s][%(name)s][%(levelname)s][%(filename)s:%(lineno)d][%(funcName)s] %(message)s'
))

logging.basicConfig(
    level=logging.INFO,
    handlers=[file_handler, console_handler]
)

# Create a logger instance for importing into other modules
logger = logging.getLogger("domain_manager")

# Add the custom filter to the logger
subdomain_filter = SubdomainActionFilter()
# logger.addFilter(subdomain_filter)

# Log configuration success
logger.debug(f"Log file path: {log_file_path}")
logger.info("Logger configured successfully.")
