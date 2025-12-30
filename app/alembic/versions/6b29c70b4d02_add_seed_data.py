"""add Seed data

Revision ID: 6b29c70b4d02
Revises: 5cdedadb6d7d
Create Date: 2025-12-29 08:33:19.006766

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '6b29c70b4d02'
down_revision: Union[str, Sequence[str], None] = '5cdedadb6d7d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
