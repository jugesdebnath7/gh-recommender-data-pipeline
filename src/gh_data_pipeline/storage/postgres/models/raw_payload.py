# src/gh_data_pipeline/storage/postgres/models/raw_payload.py

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import (
    BigInteger,
    DateTime,
    ForeignKey, 
    Index,
    Integer, 
    String, 
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from gh_data_pipeline.storage.postgres.models.base import Base


class RawPayload(Base):
    __tablename__ = "raw_github_payloads"

    __table_args__ = (
        Index(
            "ix_raw_github_payloads_resource",
            "resource_type",
            "resource_id",
        ),
        Index(
            "ix_raw_github_payloads_collection_run_id",
            "collection_run_id",
        ),
        Index(
            "ix_raw_github_payloads_fetched_at",
            "fetched_at",
        ),
        {"schema":"core"},
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    collection_run_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey(
            "core.collection_runs.id",
            ondelete="SET NULL",
        ),
        nullable=True,
    )

    resource_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    resource_id: Mapped[int | None] = mapped_column(
        BigInteger,
        nullable=True,
    )

    endpoint: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )

    response_status: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    payload: Mapped[dict[str, Any] | list[Any]] = mapped_column(
        JSONB,
        nullable=False,
    )

    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )