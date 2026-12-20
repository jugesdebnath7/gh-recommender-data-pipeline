# src/gh_data_pipeline/storage/postgres/unit_of_work.py

from __future__ import annotations

from sqlalchemy.orm import Session, sessionmaker


class UnitOfWork:
    """Manage a database session and its transaction."""

    def __init__(
        self,
        session_factory: sessionmaker[Session],
    ) -> None:
        self._session_factory = session_factory
        self._session: Session | None = None

    def __enter__(self) -> "UnitOfWork":
        """Open a new database session."""

        if self._session is not None:
            raise RuntimeError(
                "UnitOfWork is already activate."
            )

        self._session = self._session_factory()
        return self

    def __exit__(
        self, 
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: object | None,
    ) -> None:
        """Commit or roll back and always close the session."""

        if self._session is None:
            return

        try:
            if exc_type is None:
                try:
                    self._session.commit()
                except Exception:
                    self._session.rollback()
                    raise
            else:
                self._session.rollback()

        finally:
            self._session.close()
            self._session = None

    @property
    def session(self) -> Session:
        """Return the active database session."""

        if self._session is None:
            raise RuntimeError(
                "UnitOfWork is not active."
            )

        return self._session

    def commit(self) -> None:
        """Commit the current transaction."""

        self.session.commit()

    def rollback(self) -> None:
        """Roll back the current transaction."""

        self.session.rollback()
