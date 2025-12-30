from fastapi import APIRouter, Depends, status, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from modules.users.service import (
    create_profile, get_profile_by_user_id, update_profile, delete_profile
)
from sqlalchemy import select
from modules.users.models import UserProfile
from shared.pagination import paginate, PaginatedResponse
from shared.response import success_response, error_response
from modules.auth.dependencies import get_current_user, require_permission
from database import session
from pydantic import BaseModel
from typing import Optional
from modules.users.schema import UserProfileOut, UserProfileUpdate

user_router = APIRouter(prefix="/users", tags=["users"])



# GET /me/profile - get current user's profile
async def get_current_user_profile(current_user=Depends(get_current_user), db: AsyncSession = Depends(session)):
    try:
        return await get_profile_by_user_id(current_user.id, db)
    except HTTPException as e:
        if e.status_code == 404:
            # Return an empty profile object if not found
            return UserProfile(
                id=0,
                user_id=current_user.id,
                full_name=None,
                address=None,
                phone_number=None,
                profile_picture_url=None
            )
        return error_response(str(e.detail), status_code=e.status_code)

@user_router.get("/me/profile", response_model=UserProfileOut)
async def read_my_profile(profile: UserProfile = Depends(get_current_user_profile)):
    return success_response(profile)

# POST /me/profile - create current user's profile
@user_router.post("/me/profile", response_model=UserProfileOut)
async def create_my_profile(data: UserProfileUpdate, current_user=Depends(get_current_user), db: AsyncSession = Depends(session)):
    from sqlalchemy import select
    try:
        # Check if profile already exists
        result = await db.execute(select(UserProfile).where(UserProfile.user_id == current_user.id))
        existing_profile = result.scalar_one_or_none()
        if existing_profile:
            return error_response("Profile already exists", status_code=409)
        profile = await create_profile(
            user_id=current_user.id,
            db=db,
            full_name=data.full_name,
            address=data.address,
            phone_number=data.phone_number,
            profile_picture_url=data.profile_picture_url
        )
        return success_response(profile)
    except HTTPException as e:
        return error_response(str(e.detail), status_code=e.status_code)

# PUT /me/profile - update current user's profile
@user_router.put("/me/profile", response_model=UserProfileOut)
async def update_my_profile(
    data: UserProfileUpdate,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(session)
):
    try:
        profile = await update_profile(current_user.id, db, **data.dict(exclude_unset=True))
        return success_response(profile)
    except HTTPException as e:
        return error_response(str(e.detail), status_code=e.status_code)

@user_router.delete("/me/profile", status_code=status.HTTP_204_NO_CONTENT)
async def delete_my_profile(current_user=Depends(get_current_user), db: AsyncSession = Depends(session)):
    try:
        await delete_profile(current_user.id, db)
        return success_response(message="Profile deleted successfully")
    except HTTPException as e:
        return error_response(str(e.detail), status_code=e.status_code)

    
# GET /users/{id} - public profile view
@user_router.get("/{user_id}", response_model=UserProfileOut)
async def public_profile(user_id: int, db: AsyncSession = Depends(session)):
    try:
        profile = await get_profile_by_user_id(user_id, db)
        return success_response(profile)
    except HTTPException as e:
        return error_response(str(e.detail), status_code=e.status_code)


# GET /users/search - admin only user search

@user_router.get("/admin/search", response_model=PaginatedResponse, dependencies=[Depends(require_permission("view_users"))])
async def search_users(
    q: Optional[str] = None,
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(session)
):
    try:
        stmt = select(UserProfile)
        if q:
            like = f"%{q}%"
            stmt = stmt.where(
                (UserProfile.full_name.ilike(like)) |
                (UserProfile.address.ilike(like)) |
                (UserProfile.phone_number.ilike(like)) 
            )
        result = await db.execute(stmt)
        query = result.scalars()
        paginated_result = paginate(query, page, size)
        return success_response(PaginatedResponse(**paginated_result))
    except HTTPException as e:
        return error_response(str(e.detail), status_code=e.status_code)
