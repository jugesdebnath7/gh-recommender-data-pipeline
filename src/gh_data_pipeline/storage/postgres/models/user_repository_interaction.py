# ssrc/gh_data_pipeline/storage/postgres/models/user_repository_interaction.py

from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    INTEGER,
    BigInteger,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String, 
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from gh_data_pipeline.storage.postgres.models.base import Base


class UserRepositoryInteraction(Base):
    """Stores implicit interactions between GitHub users and repositories."""

    __tablename__ = "user_repository_interactions"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "repository_id",
            "interaction_type",
            name="uq_user_repository_interactions_identity",
        ),
        Index(
            "ix_user_repository_interactions_repository_type",
            "repository_id",
            "interaction_type",
        ),
        {"schema": "collaborative"},
    )

    # SQLite uses INTEGER for autoincrementing primary keys in unit tests.
    id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"),
        primary_key=True,
        autoincrement=True,
    )

    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("core.users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    repository_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("core.repositories.id", ondelete="RESTRICT"),
        nullable=False,
    )

    interaction_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="star",
        server_default="star",
    )

    # GitHub's interaction timestamp, when API provides it.
    interaction_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # When this pipeline first and most recently obsrved the interaction
    first_observed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    last_observed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    # The most recent collection run that observed this interaction.
    collection_run_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("core.collection_runs.id", ondelete="SET NULL"), 
        nullable=True,
    )

