"""initial database schema

Revision ID: c08c763ba500
Revises: 
Create Date: 2026-12-22 16:26:28.870439

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c08c763ba500'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute(
        "CREATE SCHEMA IF NOT EXISTS core"
    )
    op.execute(
        "CREATE SCHEMA IF NOT EXISTS collaborative"
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.execute(
        "DROP SCHEMA IF EXISTS collaborative"
    )
    op.execute(
        "DROP SCHEMA IF EXISTS core"
    )
