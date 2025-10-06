# tests/test_api_working.py
"""
Test cases for working API endpoints that don't require complex authentication mocking.
"""
import pytest
from httpx import AsyncClient
from fastapi.testclient import TestClient

from app.users.models import User, UserRole


class TestHealthEndpoints:
    """Test cases for health check endpoints."""
    
    def test_root_endpoint(self, sync_client: TestClient):
        """Test the root endpoint."""
        response = sync_client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert "status" in data
        assert data["status"] == "healthy"
    
    def test_health_endpoint(self, sync_client: TestClient):
        """Test the health check endpoint."""
        response = sync_client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "timestamp" in data
        assert data["status"] == "healthy"
    
    @pytest.mark.asyncio
    async def test_docs_endpoint(self, async_client: AsyncClient):
        """Test that API documentation behavior matches DEBUG setting."""
        from app.core.config import settings
        
        response = await async_client.get("/docs")
        if settings.DEBUG:
            assert response.status_code == 200
            assert "text/html" in response.headers["content-type"]
        else:
            assert response.status_code == 404  # Docs disabled in production
    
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


class TestAuthenticationRequirement:
    """Test cases for authentication requirements."""
    
    @pytest.mark.asyncio
    async def test_protected_endpoint_without_auth(self, async_client: AsyncClient):
        """Test that protected endpoints require authentication."""
        response = await async_client.get("/api/bots/protected")
        assert response.status_code == 401  # Unauthorized
    
    @pytest.mark.asyncio
    async def test_admin_endpoint_without_auth(self, async_client: AsyncClient):
        """Test that admin endpoints require authentication."""
        response = await async_client.get("/api/bots/admin-only")
        assert response.status_code == 401  # Unauthorized
    
    @pytest.mark.asyncio
    async def test_moderator_endpoint_without_auth(self, async_client: AsyncClient):
        """Test that moderator endpoints require authentication."""
        response = await async_client.get("/api/bots/moderator")
        assert response.status_code == 401  # Unauthorized
    
    @pytest.mark.asyncio
    async def test_users_me_without_auth(self, async_client: AsyncClient):
        """Test that /users/me requires authentication."""
        response = await async_client.get("/users/me")
        assert response.status_code == 401


class TestJWTAuthentication:
    """Test cases for JWT authentication endpoints."""
    
    @pytest.mark.asyncio
    async def test_jwt_login_endpoint_exists(self, async_client: AsyncClient):
        """Test that JWT login endpoint exists."""
        # Test with invalid credentials to ensure endpoint exists
        login_data = {
            "username": "nonexistent@example.com",
            "password": "wrongpassword"
        }
        
        response = await async_client.post("/auth/jwt/login", data=login_data)
        # Should return 400 (bad request) for invalid credentials, not 404
        assert response.status_code in [400, 422]  # Not 404 (not found)
    
    @pytest.mark.asyncio
    async def test_jwt_logout_endpoint_exists(self, async_client: AsyncClient):
        """Test that JWT logout endpoint exists."""
        response = await async_client.post("/auth/jwt/logout")
        # Should return 401 (unauthorized) without token, not 404
        assert response.status_code in [401, 422]  # Not 404 (not found)


class TestPasswordReset:
    """Test cases for password reset endpoints."""
    
    @pytest.mark.asyncio
    async def test_forgot_password_endpoint_exists(self, async_client: AsyncClient):
        """Test that forgot password endpoint exists."""
        reset_data = {
            "email": "test@example.com"
        }
        
        response = await async_client.post("/auth/forgot-password", json=reset_data)
        # Should return 202 (accepted) or 404/422, not 404 for missing endpoint
        assert response.status_code in [202, 400, 422]  # Not 404 (not found)
    
    @pytest.mark.asyncio
    async def test_reset_password_endpoint_exists(self, async_client: AsyncClient):
        """Test that reset password endpoint exists."""
        reset_data = {
            "token": "invalid_token",
            "password": "NewPassword123!"
        }
        
        response = await async_client.post("/auth/reset-password", json=reset_data)
        # Should return 400 (bad request) for invalid token, not 404
        assert response.status_code in [400, 422]  # Not 404 (not found)


class TestAPIStructure:
    """Test cases for API structure and endpoint availability."""
    
    @pytest.mark.asyncio
    async def test_all_expected_endpoints_exist(self, async_client: AsyncClient):
        """Test that all expected API endpoints exist (return not 404)."""
        endpoints_to_test = [
            ("/", "GET"),
            ("/health", "GET"),
            ("/openapi.json", "GET"),
            ("/auth/register", "POST"),
            ("/auth/jwt/login", "POST"),
            ("/auth/jwt/logout", "POST"),
            ("/users/me", "GET"),
            ("/api/bots/protected", "GET"),
            ("/api/bots/admin-only", "GET"),
            ("/api/bots/moderator", "GET"),
            ("/api/bots/user-profile", "GET"),
        ]
        
        for endpoint, method in endpoints_to_test:
            if method == "GET":
                response = await async_client.get(endpoint)
            elif method == "POST":
                response = await async_client.post(endpoint, json={})
            
            # Endpoint should exist (not 404) even if it requires auth or has validation errors
            assert response.status_code != 404, f"Endpoint {method} {endpoint} not found"
