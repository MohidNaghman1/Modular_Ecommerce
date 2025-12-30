
import asyncio
import sys
import os
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

# Ensure the app root is in sys.path for absolute imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from modules.auth.models import Role, Permission, RolePermission
from config import settings


PERMISSIONS = [
	"view_users",
	"assign_role",
	"create_product",
	"update_product",
	"delete_product",
	"view_products",
	"create_order",
	"view_orders",
	"update_order",
	"delete_order",
	"ban_user",
	"delete_user",
	"create_category",
	"update_category",
	"delete_category",
	"review_product",
	"update_review",
	"delete_review",
	"view_analytics",
]

ROLE_PERMISSIONS = {
	"admin": PERMISSIONS,
	"user": [
		"view_products",
		"create_order",
		"view_orders",
		"review_product",
		"update_review",
		"delete_review"
	]
}

# Adjust this to your actual async DB URL
DATABASE_URL = settings.ASYNC_DATABASE_URL

engine = create_async_engine(DATABASE_URL, echo=True, future=True)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def seed():
	async with AsyncSessionLocal() as db:
		# 1. Ensure all roles exist
		role_objs = {}
		for role_name in ROLE_PERMISSIONS.keys():
			result = await db.execute(
				Role.__table__.select().where(Role.name == role_name)
			)
			role = result.fetchone()
			if not role:
				new_role = Role(name=role_name)
				db.add(new_role)
				await db.flush()
				role_objs[role_name] = new_role
			else:
				role_objs[role_name] = await db.get(Role, role.id)

		# 2. Ensure all permissions exist
		perm_objs = {}
		for perm in PERMISSIONS:
			result = await db.execute(
				Permission.__table__.select().where(Permission.name == perm)
			)
			permission = result.fetchone()
			if not permission:
				new_perm = Permission(name=perm)
				db.add(new_perm)
				await db.flush()
				perm_objs[perm] = new_perm
			else:
				perm_objs[perm] = await db.get(Permission, permission.id)

		# 3. Ensure all role-permissions exist
		for role_name, perms in ROLE_PERMISSIONS.items():
			role = role_objs[role_name]
			for perm in perms:
				permission = perm_objs[perm]
				result = await db.execute(
					RolePermission.__table__.select().where(
						(RolePermission.role_id == role.id) & (RolePermission.permission_id == permission.id)
					)
				)
				rp = result.fetchone()
				if not rp:
					db.add(RolePermission(role_id=role.id, permission_id=permission.id))
		await db.commit()

if __name__ == "__main__":
	asyncio.run(seed())
