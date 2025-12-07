"""
Authentication service.
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from passlib.context import CryptContext
from typing import Optional
from app.auth.models import User
from app.auth.schemas import UserCreate, UserLogin
from app.auth.jwt_handler import create_access_token, create_refresh_token, verify_token
from datetime import timedelta
from app.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password."""
    return pwd_context.hash(password)


async def create_user(session: AsyncSession, user_data: UserCreate) -> User:
    """
    Create a new user.
    
    Args:
        session: Database session
        user_data: User creation data
        
    Returns:
        Created user
    """
    hashed_password = get_password_hash(user_data.password)
    
    user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=hashed_password,
        role=user_data.role,
        full_name=user_data.full_name
    )
    
    session.add(user)
    await session.commit()
    await session.refresh(user)
    
    return user


async def get_user_by_username(session: AsyncSession, username: str) -> Optional[User]:
    """Get user by username."""
    stmt = select(User).where(User.username == username)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def get_user_by_email(session: AsyncSession, email: str) -> Optional[User]:
    """Get user by email."""
    stmt = select(User).where(User.email == email)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def get_user_by_id(session: AsyncSession, user_id: int) -> Optional[User]:
    """Get user by ID."""
    stmt = select(User).where(User.id == user_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def authenticate_user(session: AsyncSession, login_data: UserLogin) -> Optional[User]:
    """
    Authenticate a user.
    
    Args:
        session: Database session
        login_data: Login credentials
        
    Returns:
        User if authenticated, None otherwise
    """
    user = await get_user_by_username(session, login_data.username)
    
    if not user:
        return None
    
    if user.is_active != "1":
        return None
    
    if not verify_password(login_data.password, user.hashed_password):
        return None
    
    return user


async def generate_tokens_for_user(user: User) -> dict:
    """
    Generate access and refresh tokens for a user.
    
    Args:
        user: User object
        
    Returns:
        Dictionary with access_token and refresh_token
    """
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    access_token = create_access_token(
        data={"sub": user.id, "username": user.username, "role": user.role.value},
        expires_delta=access_token_expires
    )
    
    refresh_token = create_refresh_token(
        data={"sub": user.id, "username": user.username}
    )
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


async def refresh_access_token(session: AsyncSession, refresh_token: str) -> Optional[dict]:
    """
    Generate new access token from refresh token.
    
    Args:
        session: Database session
        refresh_token: Refresh token string
        
    Returns:
        New tokens or None if invalid
    """
    payload = verify_token(refresh_token, token_type="refresh")
    
    if not payload:
        return None
    
    user_id = payload.get("sub")
    if not user_id:
        return None
    
    user = await get_user_by_id(session, user_id)
    if not user or user.is_active != "1":
        return None
    
    return await generate_tokens_for_user(user)

