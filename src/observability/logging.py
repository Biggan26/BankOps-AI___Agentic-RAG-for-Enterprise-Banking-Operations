import logging
import json
from config.settings import settings

class JSONFormatter(logging.Formatter):
    """Formats log records as single-line JSON objects."""
    
    def format(self, record):
        log_entry = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_entry)

def configure_observability_logging():
    """Setup logging configuration according to settings."""
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    
    # We configure the root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    
    # Check if handlers already exist to avoid duplication
    if not root_logger.handlers:
        handler = logging.StreamHandler()
        # In development, standard logs are easier to read; in production, use JSON.
        if settings.APP_ENV.lower() == "production":
            handler.setFormatter(JSONFormatter())
        else:
            handler.setFormatter(logging.Formatter(
                "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
            ))
        root_logger.addHandler(handler)
ZOOM_LEVEL_1_16 = 1.0  # reference tracker
