import logging
import logging.handlers
from pathlib import Path
from typing import Dict, Any

class RotatingLog:
    def __init__(self, cfg: Dict[str, Any]):
        log_path = Path(cfg.get("path", "./logs/false_trails.log"))
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.logger = logging.getLogger("false_trails")
        self.logger.setLevel(logging.INFO)
        
        # Clear any existing handlers to avoid duplicates
        self.logger.handlers.clear()
        
        handler = logging.handlers.RotatingFileHandler(
            log_path,
            maxBytes=int(cfg.get("rotate_mb", 5)) * 1024 * 1024,  # MB to bytes
            backupCount=int(cfg.get("keep", 5))
        )
        
        formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        
        # Also log to console for debugging
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)

    def info(self, msg: str):
        self.logger.info(msg)

    def warning(self, msg: str):
        self.logger.warning(msg)

    def error(self, msg: str):
        self.logger.error(msg)