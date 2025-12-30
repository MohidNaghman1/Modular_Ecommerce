from fastapi import APIRouter, Depends, status, HTTPException,Request
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from modules.admin.service import (
    list_users, get_user_by_id, update_user, delete_user,
    get_user_count, get_order_count, get_product_count, get_total_sales,
    ban_user, unban_user, change_user_role, get_system_status,assign_role_to_user
)
from shared.response import success_response, error_response
from shared.exceptions import AppException
from modules.auth.dependencies import require_permission
from database import session
from modules.admin.schema import UserOut, UserUpdate, AnalyticsOut, UserRoleUpdate


router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/users", response_model=List[UserOut], dependencies=[Depends(require_permission("view_users"))])
async def list_users_endpoint(db: AsyncSession = Depends(session)):
    try:
        users = await list_users(db)
        return success_response(users)
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))

@router.get("/users/{user_id}", response_model=UserOut, dependencies=[Depends(require_permission("view_users"))])
async def get_user_endpoint(user_id: int, db: AsyncSession = Depends(session)):
    try:
        user = await get_user_by_id(user_id, db)
        return success_response(user)
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 404))

@router.put("/users/{user_id}", response_model=UserOut, dependencies=[Depends(require_permission("view_users"))])
async def update_user_endpoint(user_id: int, data: UserUpdate, db: AsyncSession = Depends(session)):
    try:
        user = await update_user(user_id, db, **data.dict(exclude_unset=True))
        return success_response(user)
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))

@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_permission("delete_user"))])
async def delete_user_endpoint(user_id: int, db: AsyncSession = Depends(session)):
    try:
        await delete_user(user_id, db)
        return success_response(message="User deleted successfully")
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))


@router.post("/users/{user_id}/ban", response_model=UserOut, dependencies=[Depends(require_permission("ban_user"))])
async def ban_user_endpoint(user_id: int, db: AsyncSession = Depends(session)):
    try:
        user = await ban_user(user_id, db)
        return success_response(user)
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))

@router.post("/users/{user_id}/unban", response_model=UserOut, dependencies=[Depends(require_permission("ban_user"))])
async def unban_user_endpoint(user_id: int, db: AsyncSession = Depends(session)):
    try:
        user = await unban_user(user_id, db)
        return success_response(user)
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))

@router.put("/users/{user_id}/role", response_model=UserOut, dependencies=[Depends(require_permission("assign_role"))])
async def change_user_role_endpoint(user_id: int, data: UserRoleUpdate, db: AsyncSession = Depends(session)):
    try:
        user = await change_user_role(user_id, data.role, db)
        return success_response(user)
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))

@router.get("/system/status", dependencies=[Depends(require_permission("view_analytics"))])
async def system_status_endpoint():
    try:
        status = await get_system_status()
        return success_response(status)
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))

@router.get("/analytics", response_model=AnalyticsOut, dependencies=[Depends(require_permission("view_analytics"))])
async def analytics_endpoint(db: AsyncSession = Depends(session)):
    try:
        analytics = AnalyticsOut(
            user_count=await get_user_count(db),
            order_count=await get_order_count(db),
            product_count=await get_product_count(db),
            total_sales=await get_total_sales(db)
        )
        return success_response(analytics)
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))


@router.post("/users/{user_id}/roles", dependencies=[Depends(require_permission("assign_role"))])
async def assign_role_endpoint(user_id: int, request: Request, db: AsyncSession = Depends(session)):
    try:
        payload = await request.json()
        role_name = payload.get("role")
        if not role_name:
            return error_response("Role is required", status_code=400)
        await assign_role_to_user(user_id, role_name, db)
        return success_response(message=f"Role '{role_name}' assigned to user {user_id}")
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))
    except Exception as e:
        return error_response(str(e), status_code=400)