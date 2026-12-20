# src/gh_data_pipeline/storage/postgres/models/user.py

from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    Index,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from gh_data_pipeline.storage.postgres.models.base import Base


class User(Base):
    """Canonical GitHub user and organization record."""

    __tablename__ = "users"
    __table_args__ = (
        Index("ix_users_login", "login"),
        {"schema": "core"},
    )

    # GitHub's immutable numeric user ID.
    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
    )

    node_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    login: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    user_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    name: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    company: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    blog: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    location: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    bio: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    avatar_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    html_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    public_repos: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    public_gists: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    followers: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    following: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    site_admin: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default="false",
        nullable=False,
    )

    # Timestamps supplied by GitHub.
    github_created_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    github_updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # Timestamps maintained by our database.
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
