"""add Seed data

Revision ID: 5cdedadb6d7d
Revises: 448c8de63900
Create Date: 2025-12-29 08:01:06.291556

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5cdedadb6d7d'
down_revision: Union[str, Sequence[str], None] = '448c8de63900'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Insert 'user' and 'admin' roles
    op.execute(
        """
        INSERT INTO roles (name) VALUES ('user')
        ON CONFLICT (name) DO NOTHING;
        """
    )
    op.execute(
        """
        INSERT INTO roles (name) VALUES ('admin')
        ON CONFLICT (name) DO NOTHING;
        """
    )


def downgrade() -> None:
    """Downgrade schema."""
    # Remove 'user' and 'admin' roles
    op.execute("DELETE FROM Role WHERE name IN ('user', 'admin')")
