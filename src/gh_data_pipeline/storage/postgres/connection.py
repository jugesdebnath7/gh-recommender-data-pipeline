# src/gh_data_pipeline/storage/postgres/connection.py

from __future__ import annotations

from math import e
from threading import Lock

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from gh_data_pipeline.core.exceptions import DatabaseError
from gh_data_pipeline.core.logging import PipelineLogger
from gh_data_pipeline.core.settings import Settings, get_settings


class DatabaseConnection:
    """Manage the application's PostgreSQL engine."""

    def __init__(
        self,
        settings: Settings | None = None,
    ) -> None:
        self._settings = settings or get_settings()
        self._engine: Engine | None = None
        self._lock = Lock()

    @property
    def engine(self) -> Engine:
        """Returned the initialized SQLAlchemy engine."""

        if self._engine is None:
            raise DatabaseError(
                "Database engine has not been initialized."
            )

        return self._engine

    def initialize(self) -> Engine:
        """Initialize the shared SQLAlchemy engine."""

        with self._lock:
            if self._engine is not None:
                return self._engine

            try:
                self._engine = create_engine(
                    self._settings.postgres.dsn, 
                    pool_pre_ping=True,
                    pool_size=self._settings.postgres.pool_size,
                    pool_recycle=self._settings.postgres.pool_recycle,
                    pool_timeout=self._settings.postgres.pool_timeout,
                    max_overflow=self._settings.postgres.max_overflow,
                    echo=self._settings.debug,
                )

            except SQLAlchemyError as exc:
                raise DatabaseError(
                    "Failed to initialize the PostgreSQL engine."
                ) from exc

            return self._engine

    def health_check(self) -> bool:
        """Check whether PostgreSQL is reachable."""

        if self._engine is None:
            return False

        try:
            with self._engine.connect() as connection:
                connection.execute(text("SELECT 1"))

                return True

        except SQLAlchemyError:
            return False

    def dispose(self) -> None:
        """Dispose the engine and release pooled connections."""

        with self._lock:
            if self._engine is not None:
                self._engine.dispose()
                self._engine = None