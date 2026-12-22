# migrations/env.py

from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine, pool

from gh_data_pipeline.core.settings import get_settings
from gh_data_pipeline.storage.postgres.models.base import Base


# Importing the model registry esnsures all models are registered
# with Base.metadata before Alembic inspects the schema.

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def get_database_url() -> str:
    """Retrieve the PostgreSQL connection URL from application settings."""
    return get_settings().postgres.dsn


def run_migrations_offline() -> None:
    """Run migrations without creating a database connection."""
    context.configure(
        url=get_database_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle":"named"},
        include_schemas=True,
        compare_type=True,
        compare_server_default=True,        
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations using a live database connection."""
    connectable = create_engine(
        url=get_database_url(),
        poolclass=pool.NullPool,
    )

    try:
        with connectable.connect() as connection:
            context.configure(
                connection=connection,
                target_metadata=target_metadata,
                include_schemas=True,
                compare_type=True,
                compare_server_default=True,
            )

            with context.begin_transaction():
                context.run_migrations()

    finally:
        connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()

else:
    run_migrations_online()