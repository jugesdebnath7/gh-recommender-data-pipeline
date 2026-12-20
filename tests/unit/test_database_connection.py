# tests/unit/test_database_connection.py


from unittest.mock import MagicMixin, MagicMock, Mock

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from gh_data_pipeline.core.settings import Settings
from gh_data_pipeline.core.exceptions import DatabaseError
from gh_data_pipeline.storage.postgres.connection import DatabaseConnection
from gh_data_pipeline.storage.postgres.session import (
    create_session_factory,
)
from gh_data_pipeline.storage.postgres.unit_of_work import UnitOfWork


@pytest.fixture
def settings():
    return Settings(
        postgres={
            "url": "postgresql+psycopg://test_user:test_password@localhost:5432/test_db",
            "pool_size": 5,
            "max_overflow": 10,
            "pool_timeout": 30,
            "pool_recycle": 1800,
        }
    )


@pytest.fixture
def database(settings):
    return DatabaseConnection(settings=settings)


def test_engine_raises_when_not_initialized(database):
    with pytest.raises(DatabaseError):
        _ = database.engine


def test_health_check_returns_false_when_engine_not_initialized(
    database,
):
    assert database.health_check() is False


def test_initialize_creates_engine(database, monkeypatch):
    mock_engine = Mock()

    monkeypatch.setattr(
        "gh_data_pipeline.storage.postgres.connection.create_engine",
        lambda *args, **kwargs: mock_engine,
    )

    engine = database.initialize()

    assert engine is mock_engine
    assert database.engine is mock_engine


def test_initialize_reuses_existing_engine(database, monkeypatch):
    mock_engine = Mock()

    monkeypatch.setattr(
        "gh_data_pipeline.storage.postgres.connection.create_engine",
        lambda *args, **kwargs: mock_engine,
    )

    first_engine = database.initialize()
    second_engine = database.initialize()

    assert first_engine is second_engine


def test_health_check_returns_true_with_available_database(database):
    engine = create_engine("sqlite://")

    database._engine = engine

    assert database.health_check() is True

    engine.dispose()


def test_health_check_returns_false_when_database_fails(
    database,
    monkeypatch,
):
    mock_engine = MagicMock()
   
    mock_engine.connect.return_value.__enter__.return_value.execute.side_effect = (
        SQLAlchemyError("Database connection failed.")
    )

    monkeypatch.setattr(
        database,
        "_engine",
        mock_engine,
    )

    assert database.health_check() is False


def test_dispose_resets_engine(database):
    engine = create_engine("sqlite://")
    database._engine = engine

    database.dispose()

    assert database._engine is None


def test_session_factory_creates_session():
    engine = create_engine("sqlite://")
    session_factory = create_session_factory(engine)

    with session_factory() as session:
        assert session.is_active

    engine.dispose()


def test_unit_of_work_commits_transaction():
    engine = create_engine("sqlite://")

    with engine.begin() as connection:
        connection.execute(
            text("CREATE TABLE test_records (id INTEGER PRIMARY KEY)")
        )

    session_factory = create_session_factory(engine)

    with UnitOfWork(session_factory) as uow:
        uow.session.execute(
            text("INSERT INTO test_records (id) VALUES (1)")
        )

    with session_factory() as session:
        result = session.execute(
            text("SELECT COUNT(*) FROM test_records")
        ).scalar_one()

    assert result == 1

    engine.dispose()


def test_unit_of_work_rolls_back_transaction():
    engine = create_engine("sqlite://")

    with engine.begin() as connection:
        connection.execute(
            text("CREATE TABLE test_records (id INTEGER PRIMARY KEY)")
        )

    session_factory = create_session_factory(engine)

    with pytest.raises(ValueError):
        with UnitOfWork(session_factory) as uow:
            uow.session.execute(
                text("INSERT INTO test_records (id) VALUES (1)")
            )

            raise ValueError("Simulated failure")

    with session_factory() as session:
        result = session.execute(
            text("SELECT COUNT(*) FROM test_records")
        ).scalar_one()

    assert result == 0

    engine.dispose()
