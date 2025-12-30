"""add Permissions

Revision ID: 180fb99a60bc
Revises: 6b29c70b4d02
Create Date: 2025-12-29 08:35:18.165522

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '180fb99a60bc'
down_revision: Union[str, Sequence[str], None] = '6b29c70b4d02'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Insert permissions
    permissions = [
        "view_users",
        "assign_role",
        "create_product",
        "update_product",
        "delete_product",
        "view_products",
        "create_order",
        "view_orders",
        "ban_user",
        "delete_user",
    ]
    for perm in permissions:
        op.execute(f"""
            INSERT INTO permissions (name) VALUES ('{perm}')
            ON CONFLICT (name) DO NOTHING;
        """)

    # Insert role-permissions for admin and user
    # Get role ids
    admin_role_id = op.get_bind().execute(sa.text("SELECT id FROM roles WHERE name='admin' LIMIT 1")).scalar()
    user_role_id = op.get_bind().execute(sa.text("SELECT id FROM roles WHERE name='user' LIMIT 1")).scalar()

    # Map permissions to ids
    perm_id_map = {}
    for perm in permissions:
        perm_id = op.get_bind().execute(sa.text(f"SELECT id FROM permissions WHERE name='{perm}' LIMIT 1")).scalar()
        perm_id_map[perm] = perm_id

    # Admin gets all permissions
    for perm in permissions:
        op.execute(f"""
            INSERT INTO role_permissions (role_id, permission_id)
            VALUES ({admin_role_id}, {perm_id_map[perm]})
            ON CONFLICT DO NOTHING;
        """)

    # User gets limited permissions
    user_perms = ["view_products", "create_order", "view_orders"]
    for perm in user_perms:
        op.execute(f"""
            INSERT INTO role_permissions (role_id, permission_id)
            VALUES ({user_role_id}, {perm_id_map[perm]})
            ON CONFLICT DO NOTHING;
        """)


def downgrade() -> None:
    """Downgrade schema."""
    # Remove all inserted role_permissions
    op.execute("DELETE FROM role_permissions WHERE permission_id IN (SELECT id FROM permissions WHERE name IN ('view_users','assign_role','create_product','update_product','delete_product','view_products','create_order','view_orders','ban_user','delete_user'))")
    # Remove all inserted permissions
    op.execute("DELETE FROM permissions WHERE name IN ('view_users','assign_role','create_product','update_product','delete_product','view_products','create_order','view_orders','ban_user','delete_user')")
