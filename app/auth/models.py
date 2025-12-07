"""
Authentication models.
"""
from sqlalchemy import Column, String, Enum as SQLEnum
from app.database.base import BaseModel
import enum


class UserRole(str, enum.Enum):
    """User roles."""
    ADMIN = "admin"
    STAFF = "staff"


class User(BaseModel):
    """User model for authentication."""
    __tablename__ = "users"
    
    username = Column(String(100), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(SQLEnum(UserRole), default=UserRole.STAFF, nullable=False)
    full_name = Column(String(255), nullable=True)
    is_active = Column(String(1), default="1", nullable=False)  # Using string for MySQL compatibility

