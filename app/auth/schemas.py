"""
Authentication Pydantic schemas.
"""
from pydantic import BaseModel, EmailStr
from typing import Optional
from app.auth.models import UserRole


class UserCreate(BaseModel):
    """Schema for user creation."""
    username: str
    email: EmailStr
    password: str
    role: UserRole = UserRole.STAFF
    full_name: Optional[str] = None


class UserLogin(BaseModel):
    """Schema for user login."""
    username: str
    password: str


class Token(BaseModel):
    """Schema for token response."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenRefresh(BaseModel):
    """Schema for token refresh request."""
    refresh_token: str


class UserResponse(BaseModel):
    """Schema for user response."""
    id: int
    username: str
    email: str
    role: UserRole
    full_name: Optional[str] = None
    is_active: bool
    
    class Config:
        from_attributes = True

