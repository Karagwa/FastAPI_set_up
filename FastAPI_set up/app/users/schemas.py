# app/users/schemas.py
import uuid
from datetime import datetime
from typing import Optional
from fastapi_users import schemas
from pydantic import BaseModel, Field, validator
from app.users.models import UserRole


class UserRead(schemas.BaseUser[uuid.UUID]):
    """Schema for reading user data (public view)"""
    username: Optional[str] = Field(None, description="User's unique username")
    role: UserRole = Field(description="User's role in the system")
    created_at: datetime = Field(description="Account creation timestamp")
    updated_at: datetime = Field(description="Last update timestamp")

    class Config:
        from_attributes = True


class UserCreate(schemas.BaseUserCreate):
    """Schema for creating new users"""
    username: Optional[str] = Field(
        None, 
        min_length=3, 
        max_length=50,
        pattern=r"^[a-zA-Z0-9_-]+$",
        description="Username (3-50 chars, alphanumeric, underscore, hyphen only)"
    )
    role: UserRole = Field(default=UserRole.USER, description="User role")
    
    @validator("username")
    def validate_username(cls, v):
        if v is not None and len(v.strip()) == 0:
            raise ValueError("Username cannot be empty")
        return v


class UserUpdate(schemas.BaseUserUpdate):
    """Schema for updating user data"""
    username: Optional[str] = Field(
        None,
        min_length=3,
        max_length=50,
        pattern=r"^[a-zA-Z0-9_-]+$",
        description="Username (3-50 chars, alphanumeric, underscore, hyphen only)"
    )
    role: Optional[UserRole] = Field(None, description="User role")


class UserPublic(BaseModel):
    """Public user information (minimal data exposure)"""
    id: uuid.UUID
    username: Optional[str]
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True
