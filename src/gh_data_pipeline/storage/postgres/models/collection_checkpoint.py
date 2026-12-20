# src/gh_data_pipeline/storage/postgres/models/collection_checkpoint.py

from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer, 
    String, 
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from gh_data_pipeline.storage.postgres.models.base import Base


class CollectionCheckpoint(Base):
    """Persist collection progress for resumable pipeline execution."""

    __tablename__ = "collection_checkpoints"

    __table_args__ = (
        UniqueConstraint(
            "pipeline_name",
            "resource_type",
            "checkpoint_key",
            name="uq_collection_checkpoints_identity",
        ),
        CheckConstraint(
            "status IN ('pending', 'running', 'completed', 'failed')",
            name="valid_status",
        ),
        Index(
            "ix_collection_checkpoints_pipeline_status",
            "pipeline_name",
            "status",
        ),
        Index(
            "ix_collection_checkpoints_updated_at",
            "updated_at",
        ),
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

    resource_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    # Identifies a specific collection task or partition.
    # Examples: "repository:12345:stargazers"
    checkpoint_key: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )

    # Stores an API pagination cursor or continuation URL.
    cursor: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # Last successfully processed GitHub numeric ID, when applicable.
    last_processed_id: Mapped[int | None] = mapped_column(
        BigInteger,
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="pending",
        server_default="pending",
        nullable=False,
    )

    # Most recent collection run associated with this checkpoint.
    collection_run_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey(
            "core.collection_runs.id",
            ondelete="SET NULL",
        ),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
