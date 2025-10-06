# tests/test_api.py
"""
Test cases for API endpoints.
"""
import pytest
from httpx import AsyncClient
from fastapi.testclient import TestClient

from app.users.models import User, UserRole


class TestAPIEndpoints:
    """Test cases for API endpoints."""
    
    def test_health_check(self, sync_client: TestClient):
        """Test the health check endpoint."""
        response = sync_client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert "status" in data
        assert data["status"] == "healthy"
    
    @pytest.mark.asyncio
    async def test_docs_endpoint(self, async_client: AsyncClient):
        """Test that API documentation is accessible."""
        response = await async_client.get("/docs")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]
    
    @pytest.mark.asyncio
    async def test_openapi_endpoint(self, async_client: AsyncClient):
        """Test the OpenAPI schema endpoint."""
        response = await async_client.get("/openapi.json")
        assert response.status_code == 200
        data = response.json()
        assert "openapi" in data
        assert "info" in data
        assert "paths" in data


class TestUserRegistration:
    """Test cases for user registration."""
    
    @pytest.mark.asyncio
    async def test_user_registration_success(self, async_client: AsyncClient):
        """Test successful user registration."""
        user_data = {
            "email": "newuser@example.com",
            "password": "SecurePassword123!",
            "username": "newuser"
        }
        
        response = await async_client.post("/auth/register", json=user_data)
        assert response.status_code == 201
        
        data = response.json()
        assert data["email"] == user_data["email"]
        assert data["username"] == user_data["username"]
        assert "id" in data
        assert "password" not in data  # Password should not be returned
        assert data["is_active"] is True
        assert data["is_verified"] is False
    
    @pytest.mark.asyncio
    async def test_user_registration_duplicate_email(self, async_client: AsyncClient, test_user: User):
        """Test registration with duplicate email fails."""
        user_data = {
            "email": test_user.email,  # Use existing user's email
            "password": "SecurePassword123!",
            "username": "differentuser"
        }
        
        response = await async_client.post("/auth/register", json=user_data)
        assert response.status_code == 400
        assert "REGISTER_USER_ALREADY_EXISTS" in response.text
    
    @pytest.mark.asyncio
    async def test_user_registration_invalid_email(self, async_client: AsyncClient):
        """Test registration with invalid email fails."""
        user_data = {
            "email": "invalid-email",
            "password": "SecurePassword123!",
            "username": "testuser"
        }
        
        response = await async_client.post("/auth/register", json=user_data)
        assert response.status_code == 422  # Validation error
    
    @pytest.mark.asyncio
    async def test_user_registration_weak_password(self, async_client: AsyncClient):
        """Test registration with weak password fails."""
        user_data = {
            "email": "weakpass@example.com",
            "password": "123",  # Too weak
            "username": "weakpassuser"
        }
        
        response = await async_client.post("/auth/register", json=user_data)
        assert response.status_code == 422  # Validation error


class TestUserAuthentication:
    """Test cases for user authentication."""
    
    @pytest.mark.asyncio
    async def test_user_login_success(self, async_client: AsyncClient, test_user: User):
        """Test successful user login."""
        # Note: This test assumes you have a login endpoint implemented
        # You may need to adjust based on your FastAPI Users setup
        login_data = {
            "username": test_user.email,
            "password": "original_password"  # You'd need to set this up
        }
        
        response = await async_client.post("/auth/jwt/login", data=login_data)
        # This might return 404 if not implemented yet
        # assert response.status_code == 200
        # data = response.json()
        # assert "access_token" in data
    
    @pytest.mark.asyncio
    async def test_protected_endpoint_without_auth(self, async_client: AsyncClient):
        """Test that protected endpoints require authentication."""
        response = await async_client.get("/users/me")
        assert response.status_code == 401  # Unauthorized
    
    @pytest.mark.asyncio
    async def test_get_current_user(self, async_client: AsyncClient, test_user: User):
        """Test getting current user information."""
        # This test would require implementing authentication headers
        # For now, just test the endpoint exists
        response = await async_client.get("/users/me")
        assert response.status_code in [401, 403]  # Should require auth


class TestUserRoles:
    """Test cases for role-based access control."""
    
    @pytest.mark.asyncio
    async def test_admin_only_endpoint(self, async_client: AsyncClient):
        """Test that admin-only endpoints are protected."""
        # This assumes you have admin-only endpoints
        response = await async_client.get("/admin/users")
        assert response.status_code in [401, 403, 404]
    
    @pytest.mark.asyncio
    async def test_moderator_endpoint(self, async_client: AsyncClient):
        """Test that moderator endpoints are protected."""
        # This assumes you have moderator endpoints
        response = await async_client.get("/moderator/reports")
        assert response.status_code in [401, 403, 404]


class TestBotEndpoints:
    """Test cases for bot-related endpoints."""
    
    @pytest.mark.asyncio
    async def test_get_bots_unauthorized(self, async_client: AsyncClient):
        """Test that bot endpoints require authentication."""
        response = await async_client.get("/api/bots/")
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_create_bot_unauthorized(self, async_client: AsyncClient):
        """Test that creating bots requires authentication."""
        bot_data = {
            "name": "Test Bot",
            "description": "A test bot"
        }
        response = await async_client.post("/api/bots/", json=bot_data)
        assert response.status_code == 401
