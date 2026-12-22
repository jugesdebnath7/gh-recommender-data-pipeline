# src/gh_data_pipeline/storage/postgres/repositories/user_repository.py

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from gh_data_pipeline.storage.postgres import session
from gh_data_pipeline.storage.postgres.models import user
from gh_data_pipeline.storage.postgres.models.user import User


class UserRepository:
    """Handles persistence and retrival of GitHub users."""
    def __init__(
        self,
        session: Session
    ) -> None:
        self._session = session

    def upsert(
        self, 
        user_data: Mapping[str, Any]
    ) -> User:
        """Insert a user or update the existing record by GitHub ID."""

        values = dict(user_data)

        if "id" not in values:
            raise ValueError("GitHub user ID is required.")

        statement = insert(User).values(**values)

        update_values = {
            key: value
            for key, value in values.items()
            if key not in {"id", "db_created_at", "db_updated_at"}
        }

        update_values["db_updated_at"] = func.now()

        statement = statement.on_conflict_do_update(
            index_elements=[User.id],
            set_=update_values,
        ).returning(User)

        return self._session.execute(statement).scalar_one()

    def upsert_many(
        self,
        users_data: Sequence[Mapping[str, Any]],
    ) -> list[User]:
        """Base insert or update by their GitHub IDs."""