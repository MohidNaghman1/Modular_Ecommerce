from modules.auth.models import User
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from modules.auth.service import verify_access_token, get_user_by_id, user_has_permission
from database import session
from sqlalchemy.ext.asyncio import AsyncSession

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")

async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(session)):
    user_id = verify_access_token(token)
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    user = await get_user_by_id(user_id, db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    return user

def require_permission(permission_name: str):
    async def permission_checker(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(session)):
        if not await user_has_permission(current_user, permission_name, db):
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return current_user
    return permission_checker
