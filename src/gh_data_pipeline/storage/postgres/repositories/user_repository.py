
# src/gh_data_pipeline/storage/postgres/repositories/user_repository.py

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from gh_data_pipeline.storage.postgres.models.user import User


class UserRepository:
    """Handles persistence and retrieval of GitHub users."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def upsert(
        self,
        user_data: Mapping[str, Any],
    ) -> User:
        """Insert or update a user using their GitHub ID."""

        record = dict(user_data)

        if "id" not in record:
            raise ValueError("GitHub user ID is required.")

        statement = insert(User).values(**record)

        update_values = {
            key: getattr(statement.excluded, key)
            for key in record
            if key not in {"id", "db_created_at", "db_updated_at"}
        }

        update_values["db_updated_at"] = func.now()

        statement = (
            statement
            .on_conflict_do_update(
                index_elements=[User.id],
                set_=update_values,
            )
            .returning(User)
        )

        result = self._session.execute(statement)

        return result.scalar_one()

    def upsert_many(
        self,
        users_data: Sequence[Mapping[str, Any]],
    ) -> list[User]:
        """Batch insert or update users by their GitHub IDs."""

        if not users_data:
            return []

        # Deduplicate by GitHub ID, keeping the last occurrence.
        deduplicated: dict[int, dict[str, Any]] = {}

        for user_data in users_data:
            record = dict(user_data)

            if "id" not in record:
                raise ValueError(
                    "Every GitHub user must have an ID."
                )

            deduplicated[record["id"]] = record

        records = list(deduplicated.values())

        # Ensure consistent column structure.
        expected_keys = set(records[0])

        if any(set(record) != expected_keys for record in records):
            raise ValueError(
                "All user records in a batch must contain the same fields."
            )

        statement = insert(User).values(records)

        update_values = {
            key: getattr(statement.excluded, key)
            for key in records[0]
            if key not in {"id", "db_created_at", "db_updated_at"}
        }

        update_values["db_updated_at"] = func.now()

        statement = (
            statement
            .on_conflict_do_update(
                index_elements=[User.id],
                set_=update_values,
            )
            .returning(User)
        )

        result = self._session.execute(statement)

        return list(result.scalars().all())

    def get_by_id(
        self,
        user_id: int,
    ) -> User | None:
        """Retrieve a user by GitHub numeric ID."""

        statement = select(User).where(User.id == user_id)

        return self._session.execute(
            statement
        ).scalar_one_or_none()

    def get_by_login(
        self,
        login: str,
    ) -> User | None:
        """Retrieve a user by GitHub login."""

        statement = select(User).where(User.login == login)

        return self._session.execute(
            statement
        ).scalar_one_or_none()

    def exists(
        self,
        user_id: int,
    ) -> bool:
        """Check whether a GitHub user exists."""

        statement = (
            select(User.id)
            .where(User.id == user_id)
            .exists()
        )

        return bool(self._session.scalar(select(statement)))
