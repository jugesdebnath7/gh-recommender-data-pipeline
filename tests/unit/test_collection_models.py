# tests/unit/test_collection_models.py


from sqlalchemy import (
    BigInteger, 
    DateTime, 
    ForeignKey, 
    Integer,
)
from sqlalchemy.dialects.postgresql import JSONB

from gh_data_pipeline.storage.postgres.models import (
    Base,
    CollectionRun,
    RawPayload,
)


# =========================================================
# Model registration
# =========================================================

def test_collection_models_are_registered():
    assert "core.collection_runs" in Base.metadata.tables
    assert "core.raw_github_payloads" in Base.metadata.tables


# =========================================================
# CollectionRun model
# =========================================================

def test_collection_run_table_configuration():
    assert CollectionRun.__tablename__ == "collection_runs"
    assert CollectionRun.__table__.schema == "core"


def test_collection_run_primary_key():
    column = CollectionRun.__table__.c.id

    assert column.primary_key is True
    assert isinstance(column.type, Integer)


def test_collection_run_required_columns():
    table = CollectionRun.__table__

    assert table.c.pipeline_name.nullable is False
    assert table.c.status.nullable is False
    assert table.c.started_at.nullable is False


def test_collection_run_status_default():
    column = CollectionRun.__table__.c.status

    assert column.default.arg == "running"
    assert column.server_default is not None


def test_collection_run_counter_defaults():
    table = CollectionRun.__table__

    counter_columns = [
        "records_processed",
        "records_created",
        "records_updated",
        "records_failed",
    ]

    for column_name in counter_columns:
        column = table.c[column_name]

        assert isinstance(column.type, Integer)
        assert column.nullable is False
        assert column.default.arg == 0
        assert column.server_default is not None


def test_collection_run_configuration_uses_jsonb():
    column = CollectionRun.__table__.c.configuration

    assert isinstance(column.type, JSONB)
    assert column.nullable is True


def test_collection_run_timestamps():
    table = CollectionRun.__table__

    assert isinstance(table.c.started_at.type, DateTime)
    assert isinstance(table.c.completed_at.type, DateTime)
    assert isinstance(table.c.db_created_at.type, DateTime)
    assert isinstance(table.c.db_updated_at.type, DateTime)

    assert table.c.started_at.server_default is not None
    assert table.c.db_created_at.server_default is not None
    assert table.c.db_updated_at.onupdate is not None


def test_collection_run_has_status_constraint():
    constraints = CollectionRun.__table__.constraints

    assert any(
        constraint.name == "ck_collection_runs_valid_status"
        for constraint in constraints
    )


# =========================================================
# RawPayload model
# =========================================================

def test_raw_payload_table_configuration():
    assert RawPayload.__tablename__ == "raw_github_payloads"
    assert RawPayload.__table__.schema == "core"


def test_raw_payload_primary_key():
    column = RawPayload.__table__.c.id

    assert column.primary_key is True
    assert isinstance(column.type, BigInteger)


def test_raw_payload_uses_jsonb():
    column = RawPayload.__table__.c.payload

    assert isinstance(column.type, JSONB)
    assert column.nullable is False


def test_raw_payload_collection_run_foreign_key():
    column = RawPayload.__table__.c.collection_run_id

    assert column.nullable is True

    foreign_keys = list(column.foreign_keys)

    assert len(foreign_keys) == 1
    assert isinstance(foreign_keys[0], ForeignKey)
    assert foreign_keys[0].target_fullname == "core.collection_runs.id"
    assert foreign_keys[0].ondelete == "SET NULL"


def test_raw_payload_required_columns():
    table = RawPayload.__table__

    assert table.c.resource_type.nullable is False
    assert table.c.endpoint.nullable is False
    assert table.c.payload.nullable is False


def test_raw_payload_resource_id_uses_bigint():
    column = RawPayload.__table__.c.resource_id

    assert isinstance(column.type, BigInteger)
    assert column.nullable is True


def test_raw_payload_fetched_at():
    column = RawPayload.__table__.c.fetched_at

    assert isinstance(column.type, DateTime)
    assert column.nullable is False
    assert column.server_default is not None
