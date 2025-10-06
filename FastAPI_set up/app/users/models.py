# app/users/models.py
from datetime import datetime
from fastapi_users.db import SQLAlchemyBaseUserTableUUID
from sqlalchemy import String, Column, DateTime, Enum as SQLEnum
from app.db.session import Base
import enum


class UserRole(str, enum.Enum):
    """User role enumeration for type safety"""
    USER = "user"
    ADMIN = "admin"
    MODERATOR = "moderator"
    
#We can later change the roles or add more roles as needed


class User(SQLAlchemyBaseUserTableUUID, Base):
    """
    User model extending FastAPI Users base table with additional fields.
    
    Inherited fields from SQLAlchemyBaseUserTableUUID:
    - id: UUID (primary key)
    - email: str (unique, indexed)
    - hashed_password: str
    - is_active: bool (default=True)
    - is_superuser: bool (default=False) 
    - is_verified: bool (default=False)
    """
    __tablename__ = "users"
    
    # Custom fields
    username = Column(
        String(50), 
        unique=True, 
        index=True, 
        nullable=True,
        comment="Unique username for the user"
    )
    
    role = Column(
        SQLEnum(UserRole),
        index=True,
        nullable=False,
        default=UserRole.USER,
        comment="User role for authorization"
    )
    
    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
        comment="User creation timestamp"
    )
    
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
        comment="Last update timestamp"
    )
    
    def __repr__(self) -> str:
        return f"<User(id={self.id}, email={self.email}, role={self.role})>"

# Added custom fields:
    # username: str
    # role: str

# What does index=True do in SQLAlchemy Column?
# It creates a database index on that column to improve query performance when filtering or searching by that column.
# What does database index mean?
# A database index is a data structure that improves the speed of data retrieval operations on a database table at the cost of additional writes and storage space to maintain the index data structure.
