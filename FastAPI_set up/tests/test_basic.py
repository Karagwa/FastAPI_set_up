# test_basic.py - Simple test to verify setup
"""
Basic test to verify the test setup works with SQLite.
"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.users.models import User, UserRole


@pytest.mark.asyncio
async def test_basic_setup(test_session: AsyncSession):
    """Test that basic test setup works."""
    # This test should pass if the database setup is working
    assert test_session is not None


@pytest.mark.asyncio
async def test_user_creation_sqlite(test_session: AsyncSession):
    """Test basic user creation with SQLite."""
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
