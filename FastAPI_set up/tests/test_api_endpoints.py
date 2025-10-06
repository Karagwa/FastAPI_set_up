# tests/test_api_endpoints.py
"""
Test cases for API endpoints with proper authentication.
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


class TestAuthentication:
    """Test cases for authentication endpoints."""
    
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


class TestAuthenticatedEndpoints:
    """Test cases for authenticated endpoint access."""
    
    @pytest.mark.asyncio
    async def test_user_protected_endpoint(self, authenticated_user_client: AsyncClient, test_user: User):
        """Test that regular users can access protected endpoints."""
        response = await authenticated_user_client.get("/api/bots/protected")
        assert response.status_code == 200
        
        data = response.json()
        assert data["message"] == f"Hello {test_user.email}"
        assert data["user_id"] == str(test_user.id)
        assert data["role"] == test_user.role.value
        assert data["username"] == test_user.username
    
    @pytest.mark.asyncio
    async def test_user_profile_endpoint(self, authenticated_user_client: AsyncClient, test_user: User):
        """Test that users can get their profile."""
        response = await authenticated_user_client.get("/api/bots/user-profile")
        assert response.status_code == 200
        
        data = response.json()
        # UserPublic schema only includes id, username, is_active, created_at
        assert data["id"] == str(test_user.id)
        assert data["username"] == test_user.username
        assert data["is_active"] == test_user.is_active
        assert "created_at" in data
    
    @pytest.mark.asyncio
    async def test_user_cannot_access_admin_endpoint(self, authenticated_user_client: AsyncClient):
        """Test that regular users cannot access admin endpoints."""
        response = await authenticated_user_client.get("/api/bots/admin-only")
        assert response.status_code == 403  # Forbidden
    
    @pytest.mark.asyncio
    async def test_user_cannot_access_moderator_endpoint(self, authenticated_user_client: AsyncClient):
        """Test that regular users cannot access moderator endpoints."""
        response = await authenticated_user_client.get("/api/bots/moderator")
        assert response.status_code == 403  # Forbidden


class TestAdminEndpoints:
    """Test cases for admin-only endpoints."""
    
    @pytest.mark.asyncio
    async def test_admin_can_access_admin_endpoint(self, authenticated_admin_client: AsyncClient, test_admin_user: User):
        """Test that admins can access admin endpoints."""
        response = await authenticated_admin_client.get("/api/bots/admin-only")
        assert response.status_code == 200
        
        data = response.json()
        assert data["message"] == f"Hello Admin {test_admin_user.email}"
        assert data["user_id"] == str(test_admin_user.id)
        assert data["role"] == test_admin_user.role.value
        assert "sensitive admin data" in data["data"]
    
    @pytest.mark.asyncio
    async def test_admin_can_access_moderator_endpoint(self, authenticated_admin_client: AsyncClient, test_admin_user: User):
        """Test that admins can access moderator endpoints."""
        response = await authenticated_admin_client.get("/api/bots/moderator")
        assert response.status_code == 200
        
        data = response.json()
        assert data["message"] == f"Hello {test_admin_user.role.value.title()} {test_admin_user.email}"
        assert data["user_id"] == str(test_admin_user.id)
        assert data["role"] == test_admin_user.role.value
    
    @pytest.mark.asyncio
    async def test_admin_can_access_protected_endpoint(self, authenticated_admin_client: AsyncClient, test_admin_user: User):
        """Test that admins can access regular protected endpoints."""
        response = await authenticated_admin_client.get("/api/bots/protected")
        assert response.status_code == 200
        
        data = response.json()
        assert data["message"] == f"Hello {test_admin_user.email}"
        assert data["role"] == test_admin_user.role.value


class TestModeratorEndpoints:
    """Test cases for moderator endpoints."""
    
    @pytest.mark.asyncio
    async def test_moderator_can_access_moderator_endpoint(self, authenticated_moderator_client: AsyncClient, test_moderator_user: User):
        """Test that moderators can access moderator endpoints."""
        response = await authenticated_moderator_client.get("/api/bots/moderator")
        assert response.status_code == 200
        
        data = response.json()
        assert data["message"] == f"Hello {test_moderator_user.role.value.title()} {test_moderator_user.email}"
        assert data["user_id"] == str(test_moderator_user.id)
        assert data["role"] == test_moderator_user.role.value
    
    @pytest.mark.asyncio
    async def test_moderator_cannot_access_admin_endpoint(self, authenticated_moderator_client: AsyncClient):
        """Test that moderators cannot access admin-only endpoints."""
        response = await authenticated_moderator_client.get("/api/bots/admin-only")
        assert response.status_code == 403  # Forbidden
    
    @pytest.mark.asyncio
    async def test_moderator_can_access_protected_endpoint(self, authenticated_moderator_client: AsyncClient, test_moderator_user: User):
        """Test that moderators can access regular protected endpoints."""
        response = await authenticated_moderator_client.get("/api/bots/protected")
        assert response.status_code == 200
        
        data = response.json()
        assert data["message"] == f"Hello {test_moderator_user.email}"
        assert data["role"] == test_moderator_user.role.value


class TestUserManagementEndpoints:
    """Test cases for FastAPI Users endpoints."""
    
    @pytest.mark.asyncio
    async def test_users_me_without_auth(self, async_client: AsyncClient):
        """Test that /users/me requires authentication."""
        response = await async_client.get("/users/me")
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_users_me_with_auth(self, authenticated_user_client: AsyncClient, test_user: User):
        """Test that authenticated users can get their profile via /users/me."""
        response = await authenticated_user_client.get("/users/me")
        assert response.status_code == 200
        
        data = response.json()
        assert data["email"] == test_user.email
        assert data["username"] == test_user.username
        assert data["id"] == str(test_user.id)
        assert data["is_active"] == test_user.is_active
        assert data["is_verified"] == test_user.is_verified
    
    @pytest.mark.asyncio
    async def test_patch_users_me(self, authenticated_user_client: AsyncClient, test_user: User):
        """Test that users can update their profile."""
        update_data = {
            "username": "updated_username"
        }
        
        response = await authenticated_user_client.patch("/users/me", json=update_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["username"] == "updated_username"
        assert data["email"] == test_user.email  # Should remain unchanged
