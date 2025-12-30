from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from modules.users.models import UserProfile
from modules.auth.models import User
from fastapi import HTTPException, status


async def create_profile(user_id: int, db: AsyncSession, full_name: str = None, address: str = None, phone_number: str = None, profile_picture_url: str = None) -> UserProfile:
    result = await db.execute(select(UserProfile).where(UserProfile.user_id == user_id))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Profile already exists")
    profile = UserProfile(
        user_id=user_id,
        full_name=full_name,
        address=address,
        phone_number=phone_number,
        profile_picture_url=profile_picture_url
    )
    db.add(profile)
    await db.commit()
    await db.refresh(profile)
    return profile


async def get_profile_by_user_id(user_id: int, db: AsyncSession) -> UserProfile:
    result = await db.execute(select(UserProfile).where(UserProfile.user_id == user_id))
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found")
    return profile


async def update_profile(user_id: int, db: AsyncSession, **kwargs) -> UserProfile:
    result = await db.execute(select(UserProfile).where(UserProfile.user_id == user_id))
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found")
    for key, value in kwargs.items():
        if hasattr(profile, key) and value is not None:
            setattr(profile, key, value)
    await db.commit()
    await db.refresh(profile)
    return profile


async def delete_profile(user_id: int, db: AsyncSession) -> None:
    result = await db.execute(select(UserProfile).where(UserProfile.user_id == user_id))
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found")
    await db.delete(profile)
    await db.commit()
