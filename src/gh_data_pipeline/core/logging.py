# src/gh_data_pipeline/core/logging.py

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any

from gh_data_pipeline.core.settings import get_settings


class PipelineLogger:
    """
    Centralized application logging manager.

    Supports:
        - Console logging
        - Rotating file logging
        - Configurable log levels
        - Consistent log formatting
        - Module-specific logger instances
    """

    DEFAULT_LOG_DIR = (
        Path(__file__).resolve().parents[3] / "logs"
    )

    DEFAULT_LOG_FILE = "gh_data_pipeline.log"

    DEFAULT_MAX_BYTES = 10 * 1024 * 1024
    DEFAULT_BACKUP_COUNT = 5

    LOG_FORMAT = (
        "%(asctime)s | "
        "%(levelname)s | "
        "%(name)s | "
        "%(message)s"
    )

    DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

    def __init__(
        self,
        name: str = "gh_data_pipeline",
        log_level: str | None = None,
        log_dir: Path | str | None = None,
        log_file: str = DEFAULT_LOG_FILE,
        max_bytes: int = DEFAULT_MAX_BYTES,
        backup_count: int = DEFAULT_BACKUP_COUNT,
        console_enabled: bool = True,
        file_enabled: bool = True,
    ) -> None:

        settings = get_settings()

        self.name = name
        self.log_level = self._resolve_log_level(
            log_level or settings.log_level
        )

        self.log_dir = Path(
            log_dir if log_dir is not None else self.DEFAULT_LOG_DIR
        )

        self.log_file = log_file
        self.max_bytes = max_bytes
        self.backup_count = backup_count

        self.console_enabled = console_enabled
        self.file_enabled = file_enabled

        self._validate_configuration()

        self.logger = logging.getLogger(self.name)

        self._configure_logger()

    # -----------------------------------------------------
    # Configuration validation
    # -----------------------------------------------------

    def _validate_configuration(self) -> None:

        if not self.name.strip():
            raise ValueError("Logger name cannot be empty.")

        if not self.log_file or Path(self.log_file).name != self.log_file:
            raise ValueError("Log file must be a valid filename.")

        if self.max_bytes <= 0:
            raise ValueError("max_bytes must be greater than zero.")

        if self.backup_count < 0:
            raise ValueError("backup_count cannot be negative.")

        if not self.console_enabled and not self.file_enabled:
            raise ValueError(
                "At least one logging handler must be enabled."
            )

    # -----------------------------------------------------
    # Log level resolution
    # -----------------------------------------------------

    @staticmethod
    def _resolve_log_level(log_level: str) -> int:

        if not isinstance(log_level, str):
            raise ValueError("Log level must be a string.")

        level = getattr(
            logging,
            log_level.upper(),
            None,
        )

        if not isinstance(level, int) or isinstance(level, bool):
            raise ValueError(
                f"Invalid logging level: {log_level}"
            )

        return level

    # -----------------------------------------------------
    # Logger configuration
    # -----------------------------------------------------

    def _configure_logger(self) -> None:

        self.logger.setLevel(self.log_level)
        self.logger.propagate = False

        # Remove handlers previously configured by this class.
        for handler in self.logger.handlers[:]:

            if getattr(
                handler,
                "_pipeline_logger_handler",
                False,
            ):
                self.logger.removeHandler(handler)
                handler.close()

        formatter = logging.Formatter(
            fmt=self.LOG_FORMAT,
            datefmt=self.DATE_FORMAT,
        )

        if self.console_enabled:

            console_handler = logging.StreamHandler()

            console_handler.setLevel(self.log_level)
            console_handler.setFormatter(formatter)

            console_handler._pipeline_logger_handler = True

            self.logger.addHandler(console_handler)

        if self.file_enabled:

            self.log_dir.mkdir(
                parents=True,
                exist_ok=True,
            )

            file_handler = RotatingFileHandler(
                filename=self.log_dir / self.log_file,
                maxBytes=self.max_bytes,
                backupCount=self.backup_count,
                encoding="utf-8",
            )

            file_handler.setLevel(self.log_level)
            file_handler.setFormatter(formatter)

            file_handler._pipeline_logger_handler = True

            self.logger.addHandler(file_handler)

    # -----------------------------------------------------
    # Logger access
    # -----------------------------------------------------

    def get_logger(self) -> logging.Logger:
        """Return the configured logger instance."""

        return self.logger

    # -----------------------------------------------------
    # Logging methods
    # -----------------------------------------------------

    def debug(self, message: str, *args: Any) -> None:
        self.logger.debug(message, *args)

    def info(self, message: str, *args: Any) -> None:
        self.logger.info(message, *args)

    def warning(self, message: str, *args: Any) -> None:
        self.logger.warning(message, *args)

    def error(self, message: str, *args: Any) -> None:
        self.logger.error(message, *args)

    def critical(self, message: str, *args: Any) -> None:
        self.logger.critical(message, *args)

    def exception(self, message: str, *args: Any) -> None:
        self.logger.exception(message, *args)
