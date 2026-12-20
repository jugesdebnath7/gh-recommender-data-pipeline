# tests/unit/test_checkpoint_model.py

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer, Text

from gh_data_pipeline.storage.postgres.models import (
    Base,
    CollectionCheckpoint,
)


# =========================================================
# Model registration
# =========================================================

def test_checkpoint_model_is_registered():
    assert "core.collection_checkpoints" in Base.metadata.tables


# =========================================================
# Table configuration
# =========================================================

def test_checkpoint_table_configuration():
    assert CollectionCheckpoint.__tablename__ == "collection_checkpoints"
    assert CollectionCheckpoint.__table__.schema == "core"


def test_checkpoint_primary_key():
    column = CollectionCheckpoint.__table__.c.id

    assert column.primary_key is True
    assert isinstance(column.type, Integer)


# =========================================================
# Required and optional columns
# =========================================================

def test_checkpoint_required_columns():
    table = CollectionCheckpoint.__table__

    assert table.c.pipeline_name.nullable is False
    assert table.c.resource_type.nullable is False
    assert table.c.checkpoint_key.nullable is False
    assert table.c.status.nullable is False


def test_checkpoint_optional_columns():
    table = CollectionCheckpoint.__table__

    assert table.c.cursor.nullable is True
    assert table.c.last_processed_id.nullable is True
    assert table.c.collection_run_id.nullable is True


# =========================================================
# Cursor and processed ID
# =========================================================

def test_checkpoint_cursor_type():
    column = CollectionCheckpoint.__table__.c.cursor

    assert isinstance(column.type, Text)


def test_checkpoint_last_processed_id_type():
    column = CollectionCheckpoint.__table__.c.last_processed_id

    assert isinstance(column.type, BigInteger)


# =========================================================
# Status
# =========================================================

def test_checkpoint_status_default():
    column = CollectionCheckpoint.__table__.c.status

    assert column.default.arg == "pending"
    assert column.server_default is not None


def test_checkpoint_status_constraint():
    constraints = CollectionCheckpoint.__table__.constraints

    assert any(
        constraint.name == "ck_collection_checkpoints_valid_status"
        for constraint in constraints
    )


# =========================================================
# Uniqueness
# =========================================================

def test_checkpoint_identity_constraint():
    constraints = CollectionCheckpoint.__table__.constraints

    identity_constraint = next(
        constraint
        for constraint in constraints
        if constraint.name == "uq_collection_checkpoints_identity"
    )

    assert {
        column.name for column in identity_constraint.columns
    } == {
        "pipeline_name",
        "resource_type",
        "checkpoint_key",
    }


# =========================================================
# Collection run relationship
# =========================================================

def test_checkpoint_collection_run_foreign_key():
    column = CollectionCheckpoint.__table__.c.collection_run_id

    foreign_keys = list(column.foreign_keys)

    assert len(foreign_keys) == 1
    assert isinstance(foreign_keys[0], ForeignKey)
    assert foreign_keys[0].target_fullname == "core.collection_runs.id"
    assert foreign_keys[0].ondelete == "SET NULL"


# =========================================================
# Timestamps
# =========================================================

def test_checkpoint_timestamps():
    table = CollectionCheckpoint.__table__

    assert isinstance(table.c.created_at.type, DateTime)
    assert isinstance(table.c.updated_at.type, DateTime)

    assert table.c.created_at.server_default is not None
    assert table.c.updated_at.server_default is not None
    assert table.c.updated_at.onupdate is not None
