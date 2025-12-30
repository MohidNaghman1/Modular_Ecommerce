from fastapi import APIRouter, Depends, status, HTTPException, Cookie
from modules.auth.dependencies import get_current_user
from modules.auth.schemas import  RegisterSchema, TokenSchema, UserResponse
from fastapi.security import OAuth2PasswordRequestForm
from modules.auth.service import login_user, register_user, refresh_user_token, logout_user
from modules.auth.models import User
from database import session
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.responses import Response
from shared.response import success_response, error_response
from shared.exceptions import AppException
from sqlalchemy import select


auth_router = APIRouter(prefix="/auth", tags=["auth"])

@auth_router.post("/login", response_model=TokenSchema)
async def login(
    response: Response,  # Inject Response here
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(session)
):
    try:
        token_data = await login_user(form_data, db)
        response.set_cookie(
            key="refresh_token",
            value=token_data.refresh_token,
            httponly=True,
            secure=True,
            samesite="lax"
        )
        return token_data
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))

@auth_router.post("/token", response_model=TokenSchema)
async def token(
    response: Response,  # Inject Response here
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(session)
):
    try:
        token_data = await login_user(form_data, db)
        response.set_cookie(
            key="refresh_token",
            value=token_data.refresh_token,
            httponly=True,
            secure=True,
            samesite="lax"
        )
        return token_data
    
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))

        
@auth_router.post("/register", response_model=TokenSchema)
async def register(data: RegisterSchema, db: AsyncSession = Depends(session)):
    try:
        result = await db.execute(
            select(User).where(User.username == data.username)
        )
        existing_user_by_username = result.scalar_one_or_none()
        if existing_user_by_username:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already taken")
        token_data = await register_user(data, db)
        return success_response(token_data.dict())
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))

@auth_router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    try:
        return current_user
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))
    
@auth_router.post("/refresh", response_model=TokenSchema)
async def refresh_token(refresh_token: str, db: AsyncSession = Depends(session)):
    try:
        token_data = await refresh_user_token(refresh_token, db)
        return success_response(token_data.dict())
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))

@auth_router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(refresh_token: str = Cookie(None), db: AsyncSession = Depends(session)):
    try:
        await logout_user(refresh_token, db)
        return f"Successfully logged out"
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))

