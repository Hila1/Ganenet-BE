"""
Children Pydantic schemas.
"""
from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from datetime import date
from app.modules.children.models import ChildStatus, ChildGender, ChildLogCategory


class ChildBase(BaseModel):
    """Base child schema."""
    name: str = Field(..., min_length=1, max_length=255)
    birth_date: date
    gender: ChildGender
    parent1_name: Optional[str] = Field(None, max_length=255)
    parent1_phone: Optional[str] = Field(None, max_length=50)
    parent2_name: Optional[str] = Field(None, max_length=255)
    parent2_phone: Optional[str] = Field(None, max_length=50)
    address: Optional[str] = Field(None, max_length=500)
    number_of_siblings: int = Field(0, ge=0)
    notes: Optional[str] = None
    status: ChildStatus = ChildStatus.ACTIVE


class ChildCreate(ChildBase):
    """Schema for creating a child."""
    pass


class ChildUpdate(BaseModel):
    """Schema for updating a child."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    birth_date: Optional[date] = None
    gender: Optional[ChildGender] = None
    parent1_name: Optional[str] = Field(None, max_length=255)
    parent1_phone: Optional[str] = Field(None, max_length=50)
    parent2_name: Optional[str] = Field(None, max_length=255)
    parent2_phone: Optional[str] = Field(None, max_length=50)
    address: Optional[str] = Field(None, max_length=500)
    number_of_siblings: Optional[int] = Field(None, ge=0)
    notes: Optional[str] = None
    status: Optional[ChildStatus] = None


class ChildResponse(ChildBase):
    """Schema for child response."""
    id: int
    created_at: date
    updated_at: date
    
    class Config:
        from_attributes = True


class ChildListResponse(BaseModel):
    """Schema for list of children."""
    children: list[ChildResponse]
    total: int


# Child Log Schemas
class ChildLogBase(BaseModel):
    """Base child log schema."""
    date: date
    hour: Optional[str] = Field(None, max_length=10)
    category: ChildLogCategory
    note: str
    staff_member: Optional[str] = Field(None, max_length=255)


class ChildLogCreate(ChildLogBase):
    """Schema for creating a child log."""
    child_id: int


class ChildLogUpdate(BaseModel):
    """Schema for updating a child log."""
    date: Optional[date] = None
    hour: Optional[str] = Field(None, max_length=10)
    category: Optional[ChildLogCategory] = None
    note: Optional[str] = None
    staff_member: Optional[str] = Field(None, max_length=255)


class ChildLogResponse(ChildLogBase):
    """Schema for child log response."""
    id: int
    child_id: int
    created_at: date
    updated_at: date
    
    class Config:
        from_attributes = True


class ChildWithLogsResponse(ChildResponse):
    """Schema for child with logs."""
    logs: list[ChildLogResponse] = []

