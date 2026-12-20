# tests/unit/test_models.py

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
)

from gh_data_pipeline.storage.postgres.models import (
    Base,
    Repository,
    User,
)


# Model registration
def test_models_are_registered():
    assert "core.users" in Base.metadata.tables
    assert "core.repositories" in Base.metadata.tables


# User model
def test_user_table_configuration():
    assert User.__tablename__ == "users"
    assert User.__table__.schema == "core"


def test_user_primary_key():
    column = User.__table__.c.id

    assert column.primary_key is True
    assert isinstance(column.type, BigInteger)


def test_user_required_columns():
    table = User.__table__

    assert table.c.login.nullable is False
    assert table.c.user_type.nullable is False
    assert table.c.id.nullable is False


def test_user_optional_columns():
    table = User.__table__

    assert table.c.name.nullable is True
    assert table.c.company.nullable is True
    assert table.c.location.nullable is True
    assert table.c.bio.nullable is True


def test_user_database_timestamps():
    table = User.__table__

    assert isinstance(table.c.db_created_at.type, DateTime)
    assert isinstance(table.c.db_updated_at.type, DateTime)

    assert table.c.db_created_at.server_default is not None
    assert table.c.db_updated_at.server_default is not None
    assert table.c.db_updated_at.onupdate is not None


def test_user_site_admin_default():
    column = User.__table__.c.site_admin

    assert isinstance(column.type, Boolean)
    assert column.default.arg is False
    assert column.server_default is not None


# Repository model
def test_repository_table_configuration():
    assert Repository.__tablename__ == "repositories"
    assert Repository.__table__.schema == "core"


def test_repository_primary_key():
    column = Repository.__table__.c.id

    assert column.primary_key is True
    assert isinstance(column.type, BigInteger)


def test_repository_required_columns():
    table = Repository.__table__

    assert table.c.owner_id.nullable is False
    assert table.c.name.nullable is False
    assert table.c.full_name.nullable is False


def test_repository_foreign_key():
    column = Repository.__table__.c.owner_id

    foreign_keys = list(column.foreign_keys)

    assert len(foreign_keys) == 1
    assert foreign_keys[0].target_fullname == "core.users.id"
    assert foreign_keys[0].ondelete == "RESTRICT"


def test_repository_counters():
    table = Repository.__table__

    counter_columns = [
        "stargazers_count",
        "watchers_count",
        "forks_count",
        "open_issues_count",
    ]

    for column_name in counter_columns:
        column = table.c[column_name]

        assert isinstance(column.type, Integer)
        assert column.nullable is False
        assert column.default.arg == 0
        assert column.server_default is not None


def test_repository_boolean_defaults():
    table = Repository.__table__

    boolean_columns = [
        "private",
        "fork",
        "archived",
        "disabled",
    ]

    for column_name in boolean_columns:
        column = table.c[column_name]

        assert isinstance(column.type, Boolean)
        assert column.nullable is False
        assert column.default.arg is False
        assert column.server_default is not None


def test_repository_database_timestamps():
    table = Repository.__table__

    assert isinstance(table.c.db_created_at.type, DateTime)
    assert isinstance(table.c.db_updated_at.type, DateTime)

    assert table.c.db_created_at.server_default is not None
    assert table.c.db_updated_at.server_default is not None
    assert table.c.db_updated_at.onupdate is not None
