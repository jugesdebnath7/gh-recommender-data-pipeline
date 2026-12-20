# tests/unit/test_user_repository_interaction_model.py

from sqlalchemy import (
    BigInteger,
    DateTime,
    Integer,
    UniqueConstraint,
    column,
    table,
)
from sqlalchemy.orm import foreign

from gh_data_pipeline.storage.postgres.models import UserRepositoryInteraction


class TestUserRepositoryInteractionModel:

    def test_table_name_and_schema(self):
        table = UserRepositoryInteraction.__table__

        assert table.name == "user_repository_interactions"
        assert table.schema == "collaborative"

    def test_primary_key(self):
        table = UserRepositoryInteraction.__table__

        assert table.primary_key.columns.keys() == ["id"]
        assert isinstance(table.c.user_id.type, BigInteger)
        assert isinstance(table.c.repository_id.type, BigInteger)

        assert table.c.user_id.nullable is False
        assert table.c.repository_id.nullable is False

    def test_foreign_keys(self):
        table = UserRepositoryInteraction.__table__

        foreign_keys = {
            fk.parent.name: fk 
            for fk in table.foreign_keys
        }

        assert foreign_keys["user_id"].target_fullname == "core.users.id"
        assert foreign_keys["repository_id"].target_fullname == "core.repositories.id"
        assert foreign_keys["collection_run_id"].target_fullname == (
            "core.collection_runs.id"
        )

    def test_foreign_key_delete_behaviour(self):
        table = UserRepositoryInteraction.__table__

        foreign_keys = {
            fk.parent.name: fk
            for fk in table.foreign_keys
        }

        assert foreign_keys["user_id"].ondelete == "RESTRICT"
        assert foreign_keys["repository_id"].ondelete == "RESTRICT"
        assert foreign_keys["collection_run_id"].ondelete == "SET NULL"

    def test_interaction_type_defaults_to_star(self):
        column = UserRepositoryInteraction.__table__.c.interaction_type

        assert column.nullable is False
        assert column.default.arg == "star"
        assert column.server_default is not None

    def test_interaction_timestamp_is_optional(self):
        column = UserRepositoryInteraction.__table__.c.interaction_at

        assert isinstance(column.type, DateTime)
        assert column.type.timezone is True
        assert column.nullable is True

    def test_observation_timestamps_are_required(self):
        table = UserRepositoryInteraction.__table__

        for column_name in ("first_observed_at", "last_observed_at"):
            column = table.c[column_name]

            assert isinstance(column.type, DateTime)
            assert column.type.timezone is True
            assert column.nullable is False
            assert column.server_default is not None

    def test_collection_runs_id_is_optional(self):
        column = UserRepositoryInteraction.__table__.c.collection_run_id

        assert isinstance(column.type, Integer)
        assert column.nullable is True

    def test_unique_interaction_constraint(self):
        table = UserRepositoryInteraction.__table__

        unique_constraints = [
            constraint
            for constraint in table.constraints
            if isinstance(constraint, UniqueConstraint)
        ]

        assert any(
            constraint.name == "uq_user_repository_interactions_identity"
            and list(constraint.columns.keys())
            == ["user_id", "repository_id", "interaction_type"]
            for constraint in unique_constraints
        )

    def test_repository_interaction_index(self):
        table = UserRepositoryInteraction.__table__

        indexes = {
            index.name: list(index.columns.keys())
            for index in table.indexes
        }

        assert indexes["ix_user_repository_interactions_repository_type"] == [
            "repository_id",
            "interaction_type",
        ]
