import psutil
import platform
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from modules.auth.models import User,Role,UserRole
from modules.orders.models import Order
from modules.products.models import Product
from fastapi import HTTPException,status
from typing import List

async def list_users(db: AsyncSession) -> List[User]:
    result = await db.execute(select(User).order_by(User.id))
    return result.scalars().all()

async def get_user_by_id(user_id: int, db: AsyncSession) -> User:
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

async def delete_user(user_id: int, db: AsyncSession) -> None:
    user = await get_user_by_id(user_id, db)
    await db.delete(user)
    await db.commit()

async def update_user(user_id: int, db: AsyncSession, **kwargs) -> User:
    user = await get_user_by_id(user_id, db)
    for key, value in kwargs.items():
        if hasattr(user, key) and value is not None:
            setattr(user, key, value)
    await db.commit()
    await db.refresh(user)
    return user


# --- Analytics ---
async def get_user_count(db: AsyncSession) -> int:
    result = await db.execute(select(User))
    return len(result.scalars().all())

async def get_order_count(db: AsyncSession) -> int:
    result = await db.execute(select(Order))
    return len(result.scalars().all())

async def get_product_count(db: AsyncSession) -> int:
    result = await db.execute(select(Product))
    return len(result.scalars().all())

async def get_total_sales(db: AsyncSession) -> int:
    result = await db.execute(select(Order).where(Order.status == "completed"))
    orders = result.scalars().all()
    return sum([o.total for o in orders]) if orders else 0


async def ban_user(user_id: int, db: AsyncSession) -> User:
    user = await get_user_by_id(user_id, db)
    user.is_banned = True
    await db.commit()
    await db.refresh(user)
    return user

async def unban_user(user_id: int, db: AsyncSession) -> User:
    user = await get_user_by_id(user_id, db)
    user.is_banned = False
    await db.commit()
    await db.refresh(user)
    return user

async def change_user_role(user_id: int, new_role: str, db: AsyncSession) -> User:
    user = await get_user_by_id(user_id, db)
    user.role = new_role
    await db.commit()
    await db.refresh(user)
    return user

async def get_system_status() -> dict:
    return {
        "cpu_percent": psutil.cpu_percent(),
        "memory": psutil.virtual_memory()._asdict(),
        "platform": platform.platform(),
        "uptime_seconds": int(psutil.boot_time())
    }

async def assign_role_to_user(user_id: int, role_name: str, db: AsyncSession) -> None:
    # Fetch the role
    result = await db.execute(select(Role).where(Role.name == role_name))
    role = result.scalar_one_or_none()
    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Role '{role_name}' not found")
    # Check if user already has this role
    result = await db.execute(select(UserRole).where(UserRole.user_id == user_id, UserRole.role_id == role.id))
    existing = result.scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"User already has role '{role_name}'")
    # Assign role
    db.add(UserRole(user_id=user_id, role_id=role.id))
    await db.commit()