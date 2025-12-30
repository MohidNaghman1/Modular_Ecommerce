import secrets
import hashlib
import jwt
from passlib.context import CryptContext
from fastapi import HTTPException, status
from modules.auth.schemas import RegisterSchema, TokenSchema
from modules.auth.models import User, RefreshToken
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from config import settings
from datetime import datetime, timedelta
from modules.auth.models import User, RefreshToken, UserRole, Role, Permission, RolePermission



SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES
REFRESH_TOKEN_EXPIRE_DAYS = settings.REFRESH_TOKEN_EXPIRE_DAYS

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def login_user(form_data, db: AsyncSession) -> TokenSchema:
    # Try to find user by username OR email
    result = await db.execute(
        select(User).where(
            (User.username == form_data.username) | (User.email == form_data.username)
        )
    )
    user = result.scalar_one_or_none()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    access_token = create_access_token(data={"user_id": user.id})
    refresh_token = create_refresh_token(user.id)

    db_refresh = RefreshToken(
        user_id=user.id,
        hash_token=hash_token(refresh_token),
        expires_at=datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    )
    db.add(db_refresh)
    await db.commit()

    return TokenSchema(
        access_token=access_token,
        token_type="bearer",
        refresh_token=refresh_token
    )

async def register_user(data: RegisterSchema, db: AsyncSession) -> TokenSchema:
    result = await db.execute(
        select(User).where(User.email == data.email)
    )
    existing_user = result.scalar_one_or_none()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    hashed_pw = get_password_hash(data.password)

    new_user = User(
        username=data.username,
        email=data.email,
        hashed_password=hashed_pw
    )
    db.add(new_user)
    await db.commit()

    await db.refresh(new_user)
    # Assign default 'user' role to new user
    result = await db.execute(
        select(Role).where(Role.name == "user")
    )
    user_role = result.scalar_one_or_none()
    if user_role:
        db.add(UserRole(user_id=new_user.id, role_id=user_role.id))
        await db.commit()

    access_token = create_access_token(data={"user_id": new_user.id})
    refresh_token = create_refresh_token(new_user.id)

    db_refresh = RefreshToken(
        user_id=new_user.id,
        hash_token=hash_token(refresh_token),
        expires_at=datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    )
    db.add(db_refresh)
    await db.commit()

    return TokenSchema(
        access_token=access_token,
        token_type="bearer",
        refresh_token=refresh_token
    )
# Password hashing helpers
def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

async def refresh_user_token(refresh_token: str, db: AsyncSession) -> TokenSchema:
    token_hash = hash_token(refresh_token)
    result = await db.execute(
        select(RefreshToken).where(
            RefreshToken.hash_token == token_hash,
            RefreshToken.revoked == False
        )
    )
    db_token = result.scalar_one_or_none()
    if not db_token or db_token.expires_at < datetime.utcnow():
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

    user = await db.get(User, db_token.user_id)
    db_token.revoked = True

    new_refresh_token = create_refresh_token(user.id)
    new_db_token = RefreshToken(
        user_id=user.id,
        hash_token=hash_token(new_refresh_token),
        expires_at=datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    )
    db.add(new_db_token)
    await db.commit()

    access_token = create_access_token(data={"user_id": user.id})

    return TokenSchema(
        access_token=access_token,
        token_type="bearer",
        refresh_token=new_refresh_token
    )

async def logout_user(refresh_token: str, db: AsyncSession) -> None:
    if not refresh_token:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Missing refresh token")
    token_hash = hash_token(refresh_token)
    result = await db.execute(
        select(RefreshToken).where(RefreshToken.hash_token == token_hash)
    )
    db_token = result.scalar_one_or_none()
    if not db_token:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid refresh token")
    db_token.revoked = True
    await db.commit()


async def get_user_by_id(user_id: int, db: AsyncSession) -> User | None:
    return await db.get(User, user_id)

async def user_has_permission(user: User, permission_name: str, db: AsyncSession) -> bool:
    result = await db.execute(
        select(UserRole).where(UserRole.user_id == user.id)
    )
    user_roles = result.scalars().all()
    role_ids = [ur.role_id for ur in user_roles]
    if not role_ids:
        return False
    result = await db.execute(
        select(Permission).join(RolePermission).where(
            RolePermission.role_id.in_(role_ids),
            Permission.name == permission_name
        )
    )
    permissions = result.scalars().all()
    return len(permissions) > 0


def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def create_refresh_token(user_id: int):
    token = secrets.token_hex(16)
    return token

def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()

def verify_access_token(token: str):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("user_id")
        if user_id is None:
            raise credentials_exception
        return user_id
    except jwt.PyJWTError:
        raise credentials_exception