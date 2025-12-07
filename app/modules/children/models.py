"""
Children models.
"""
from sqlalchemy import Column, String, Date, Integer, Text, Enum as SQLEnum, ForeignKey
from sqlalchemy.orm import relationship
from app.database.base import BaseModel
import enum


class ChildStatus(str, enum.Enum):
    """Child status options."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    GRADUATED = "graduated"


class ChildGender(str, enum.Enum):
    """Child gender options."""
    MALE = "male"
    FEMALE = "female"


class Child(BaseModel):
    """Child model."""
    __tablename__ = "children"
    
    name = Column(String(255), nullable=False, index=True)
    birth_date = Column(Date, nullable=False)
    gender = Column(SQLEnum(ChildGender), nullable=False)
    
    # Parent information
    parent1_name = Column(String(255), nullable=True)
    parent1_phone = Column(String(50), nullable=True, index=True)
    parent2_name = Column(String(255), nullable=True)
    parent2_phone = Column(String(50), nullable=True)
    
    # Additional information
    address = Column(String(500), nullable=True)
    number_of_siblings = Column(Integer, default=0, nullable=False)
    notes = Column(Text, nullable=True)
    status = Column(SQLEnum(ChildStatus), default=ChildStatus.ACTIVE, nullable=False)
    
    # Relationships
    logs = relationship("ChildLog", back_populates="child", cascade="all, delete-orphan")


class ChildLogCategory(str, enum.Enum):
    """Child log categories."""
    MOTOR_SKILLS = "motor_skills"
    SOCIAL = "social"
    GROSS_MOTOR = "gross_motor"
    FINE_MOTOR = "fine_motor"
    MEETING_PERFORMANCE = "meeting_performance"
    OTHER = "other"


class ChildLog(BaseModel):
    """Child event/log model."""
    __tablename__ = "child_logs"
    
    child_id = Column(Integer, ForeignKey("children.id", ondelete="CASCADE"), nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    hour = Column(String(10), nullable=True)  # e.g., "09:00", "10:30"
    category = Column(SQLEnum(ChildLogCategory), nullable=False)
    note = Column(Text, nullable=False)
    staff_member = Column(String(255), nullable=True)
    
    # Relationships
    child = relationship("Child", back_populates="logs")

