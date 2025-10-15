import sys
import logging
import logging.handlers
from pathlib import Path
from typing import Dict, Any

class RotatingLog:
    """
    Rotating file logger + console output.
    Config keys:
      - path: "./logs/false_trails.log"
      - rotate_mb: 5
      - keep: 5
    """
    def __init__(self, cfg: Dict[str, Any]):
        log_path = Path(cfg.get("path", "./logs/false_trails.log"))
        log_path.parent.mkdir(parents=True, exist_ok=True)

        logger = logging.getLogger("false_trails")
        logger.setLevel(logging.INFO)
        # avoid duplicate handlers if re-instantiated
        logger.handlers.clear()

        file_handler = logging.handlers.RotatingFileHandler(
            log_path,
            maxBytes=int(cfg.get("rotate_mb", 5)) * 1024 * 1024,
            backupCount=int(cfg.get("keep", 5)),
            encoding="utf-8",
        )
        console_handler = logging.StreamHandler(sys.stdout)

        fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
        file_handler.setFormatter(fmt)
        console_handler.setFormatter(fmt)

        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

        self.logger = logger

    def info(self, msg: str): self.logger.info(msg)
    def warning(self, msg: str): self.logger.warning(msg)
    def error(self, msg: str): self.logger.error(msg)
    def critical(self, msg: str): self.logger.critical(msg)
