# tests/conftest.py
"""
Pytest configuration and shared fixtures for testing.
"""
import asyncio
import pytest
import pytest_asyncio
import httpx
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
import tempfile
import os

from app.main import app
from app.db.session import get_async_session, Base
from app.core.config import settings
from app.users.models import User, UserRole

# Test database URL - use SQLite for testing
TEST_DATABASE_URL = "sqlite+aiosqlite:///test_pact.db"

# Create test engine with SQLite
test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,  # Set to True for SQL debugging
    future=True,
    # SQLite specific settings
    connect_args={"check_same_thread": False}
)

# Test session factory
TestAsyncSessionLocal = sessionmaker(
    test_engine, 
    class_=AsyncSession, 
    expire_on_commit=False
)


@pytest_asyncio.fixture(scope="function")
async def test_db():
    """Create and drop test database tables for each test function."""
    # Create all tables
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield
    
    # Drop all tables and close connections
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def test_session(test_db):
    """Create a test database session."""
    async with TestAsyncSessionLocal() as session:
        yield session


@pytest_asyncio.fixture
async def async_client(test_session):
    """Create an async HTTP client for testing."""
    
    async def override_get_async_session():
        yield test_session
    
    app.dependency_overrides[get_async_session] = override_get_async_session
    
    async with AsyncClient(
        transport=httpx.ASGITransport(app=app), 
        base_url="http://test",
        headers={"host": "localhost"}
    ) as client:
        yield client
    
    app.dependency_overrides.clear()


@pytest.fixture
def sync_client():
    """Create a synchronous HTTP client for testing."""
    return TestClient(app, headers={"host": "localhost"})


@pytest_asyncio.fixture
async def test_user(test_session: AsyncSession):
    """Create a test user in the database."""
    user = User(
        email="test@example.com",
        hashed_password="hashed_password_123",
        username="testuser",
        role=UserRole.USER,
        is_active=True,
        is_verified=True
    )
    test_session.add(user)
    await test_session.commit()
    await test_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def test_admin_user(test_session: AsyncSession):
    """Create a test admin user in the database."""
    admin_user = User(
        email="admin@example.com",
        hashed_password="hashed_admin_password_123",
        username="adminuser",
        role=UserRole.ADMIN,
        is_active=True,
        is_verified=True,
        is_superuser=True
    )
    test_session.add(admin_user)
    await test_session.commit()
    await test_session.refresh(admin_user)
    return admin_user


@pytest_asyncio.fixture
async def test_moderator_user(test_session: AsyncSession):
    """Create a test moderator user in the database."""
    mod_user = User(
        email="moderator@example.com",
        hashed_password="hashed_mod_password_123",
        username="moduser",
        role=UserRole.MODERATOR,
        is_active=True,
        is_verified=True
    )
    test_session.add(mod_user)
    await test_session.commit()
    await test_session.refresh(mod_user)
    return mod_user


# Authentication helper fixtures
@pytest_asyncio.fixture
async def authenticated_user_client(async_client: AsyncClient, test_user: User):
    """Create an authenticated client for regular user."""
    from app.users.setup import fastapi_users
    
    # Mock the core fastapi-users dependency
    async def mock_current_user():
        return test_user
    
    # Override the fastapi-users current_user dependency
    current_user_dep = fastapi_users.current_user(active=True)
    app.dependency_overrides[current_user_dep] = mock_current_user
    
    yield async_client
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def authenticated_admin_client(async_client: AsyncClient, test_admin_user: User):
    """Create an authenticated client for admin user."""
    from app.users.setup import fastapi_users
    
    async def mock_current_user():
        return test_admin_user
    
    current_user_dep = fastapi_users.current_user(active=True)
    app.dependency_overrides[current_user_dep] = mock_current_user
    
    yield async_client
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def authenticated_moderator_client(async_client: AsyncClient, test_moderator_user: User):
    """Create an authenticated client for moderator user."""
    from app.users.setup import fastapi_users
    
    async def mock_current_user():
        return test_moderator_user
    
    current_user_dep = fastapi_users.current_user(active=True)
    app.dependency_overrides[current_user_dep] = mock_current_user
    
    yield async_client
    app.dependency_overrides.clear()


# Event loop fixture for pytest-asyncio
@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session", autouse=True)
def cleanup_test_db():
    """Clean up test database file after all tests."""
    yield
    # Dispose of the engine to close all connections
    try:
        import asyncio
        asyncio.run(test_engine.dispose())
    except:
        pass
    
    # Clean up the test database file
    test_db_file = "test_pact.db"
    if os.path.exists(test_db_file):
        try:
            os.remove(test_db_file)
        except PermissionError:
            # File is still in use, skip cleanup
            pass
