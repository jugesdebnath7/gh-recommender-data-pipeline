# src/gh_data_pipeline/storage/postgres/models/collection_run.py

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Index,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from gh_data_pipeline.storage.postgres.models.base import Base


class CollectionRun(Base):
    """Track the execution and outcome of a collection pipeline."""

    __tablename__ = "collection_runs"

    __table_args__ = (
        CheckConstraint(
            "records_processed >= 0",
            name="records_processed_non_negative",
        ),
        CheckConstraint(
            "records_created >= 0",
            name="records_created_non_negative",
        ),
        CheckConstraint(
            "records_updated >= 0",
            name="records_updated_non_negative",
        ),
        CheckConstraint(
            "records_failed >= 0",
            name="records_failed_non_negative",
        ),
        CheckConstraint(
            "status IN ('running', 'completed', 'failed', "
            "'cancelled', 'partial')",
            name="valid_status",
        ),
        Index("ix_collection_runs_pipeline_name", "pipeline_name"),
        Index("ix_collection_runs_status", "status"),
        Index("ix_collection_runs_started_at", "started_at"),
        {"schema": "core"},
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    pipeline_name: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="running",
        server_default="running",
        nullable=False,
    )

    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    records_processed: Mapped[int] = mapped_column(
        Integer,
        default=0,
        server_default="0",
        nullable=False,
    )

    records_created: Mapped[int] = mapped_column(
        Integer,
        default=0,
        server_default="0",
        nullable=False,
    )

    records_updated: Mapped[int] = mapped_column(
        Integer,
        default=0,
        server_default="0",
        nullable=False,
    )

    records_failed: Mapped[int] = mapped_column(
        Integer,
        default=0,
        server_default="0",
        nullable=False,
    )

    configuration: Mapped[dict[str, Any] | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    db_created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    db_updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
