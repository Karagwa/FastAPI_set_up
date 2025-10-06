# tests/test_models.py
"""
Test cases for database models.
"""
import pytest
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from app.users.models import User, UserRole


class TestUserModel:
    """Test cases for the User model."""
    
    @pytest.mark.asyncio
    async def test_user_creation(self, test_session: AsyncSession):
        """Test basic user creation."""
        user = User(
            email="test@example.com",
            hashed_password="hashed_password",
            username="testuser",
            role=UserRole.USER
        )
        
        test_session.add(user)
        await test_session.commit()
        await test_session.refresh(user)
        
        assert user.id is not None
        assert user.email == "test@example.com"
        assert user.username == "testuser"
        assert user.role == UserRole.USER
        assert user.is_active is True
        assert user.is_verified is False
        assert user.is_superuser is False
        assert isinstance(user.created_at, datetime)
        assert isinstance(user.updated_at, datetime)
    
    @pytest.mark.asyncio
    async def test_user_role_enum(self, test_session: AsyncSession):
        """Test that UserRole enum works correctly."""
        # Test USER role
        user = User(
            email="user@example.com",
            hashed_password="hashed_password",
            username="normaluser",
            role=UserRole.USER
        )
        test_session.add(user)
        
        # Test ADMIN role
        admin = User(
            email="admin@example.com",
            hashed_password="hashed_password",
            username="adminuser",
            role=UserRole.ADMIN
        )
        test_session.add(admin)
        
        # Test MODERATOR role
        moderator = User(
            email="moderator@example.com",
            hashed_password="hashed_password",
            username="moduser",
            role=UserRole.MODERATOR
        )
        test_session.add(moderator)
        
        await test_session.commit()
        
        assert user.role == UserRole.USER
        assert admin.role == UserRole.ADMIN
        assert moderator.role == UserRole.MODERATOR
        
        # Test string values
        assert user.role.value == "user"
        assert admin.role.value == "admin"
        assert moderator.role.value == "moderator"
    
    @pytest.mark.asyncio
    async def test_user_timestamps(self, test_session: AsyncSession):
        """Test that created_at and updated_at timestamps work correctly."""
        user = User(
            email="timestamp@example.com",
            hashed_password="hashed_password",
            username="timestampuser",
            role=UserRole.USER
        )
        
        # Store creation time
        before_creation = datetime.utcnow()
        test_session.add(user)
        await test_session.commit()
        await test_session.refresh(user)
        after_creation = datetime.utcnow()
        
        # Check created_at is set correctly
        assert before_creation <= user.created_at <= after_creation
        assert before_creation <= user.updated_at <= after_creation
        
        # Store the original timestamps
        original_created_at = user.created_at
        original_updated_at = user.updated_at
        
        # Update the user
        user.username = "updated_username"
        await test_session.commit()
        await test_session.refresh(user)
        
        # Check that created_at didn't change but updated_at did
        assert user.created_at == original_created_at
        assert user.updated_at >= original_updated_at
    
    @pytest.mark.asyncio
    async def test_user_repr(self, test_session: AsyncSession):
        """Test the User __repr__ method."""
        user = User(
            email="repr@example.com",
            hashed_password="hashed_password",
            username="repruser",
            role=UserRole.ADMIN
        )
        
        test_session.add(user)
        await test_session.commit()
        await test_session.refresh(user)
        
        repr_str = repr(user)
        assert "User(" in repr_str
        assert f"id={user.id}" in repr_str
        assert "email=repr@example.com" in repr_str
        assert "role=UserRole.ADMIN" in repr_str
    
    @pytest.mark.asyncio
    async def test_user_unique_constraints(self, test_session: AsyncSession):
        """Test that unique constraints work correctly."""
        # Create first user
        user1 = User(
            email="unique@example.com",
            hashed_password="hashed_password",
            username="uniqueuser",
            role=UserRole.USER
        )
        test_session.add(user1)
        await test_session.commit()
        
        # Try to create user with same email (should fail)
        user2 = User(
            email="unique@example.com",  # Same email
            hashed_password="hashed_password",
            username="differentuser",
            role=UserRole.USER
        )
        test_session.add(user2)
        
        with pytest.raises(Exception):  # Should raise IntegrityError
            await test_session.commit()
    
    def test_user_role_enum_values(self):
        """Test UserRole enum values are correct."""
        assert UserRole.USER == "user"
        assert UserRole.ADMIN == "admin"
        assert UserRole.MODERATOR == "moderator"
        
        # Test all values are accessible
        all_roles = list(UserRole)
        assert len(all_roles) == 3
        assert UserRole.USER in all_roles
        assert UserRole.ADMIN in all_roles
        assert UserRole.MODERATOR in all_roles
