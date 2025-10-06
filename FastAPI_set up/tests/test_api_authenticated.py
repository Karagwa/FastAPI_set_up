# tests/test_api_authenticated.py
"""
Test cases for authenticated API endpoints using real JWT tokens.
"""
import pytest
from httpx import AsyncClient
from fastapi.testclient import TestClient

from app.users.models import User, UserRole


class TestRealAuthentication:
    """Test cases using real JWT authentication."""
    
    @pytest.mark.asyncio
    async def test_full_user_flow_with_jwt(self, async_client: AsyncClient):
        """Test complete user registration, login, and authenticated access."""
        # Step 1: Register a new user
        user_data = {
            "email": "jwtuser@example.com",
            "password": "SecurePassword123!",
            "username": "jwtuser"
        }
        
        register_response = await async_client.post("/auth/register", json=user_data)
        assert register_response.status_code == 201
        
        # Step 2: Login to get JWT token
        login_data = {
            "username": user_data["email"],
            "password": user_data["password"]
        }
        
        login_response = await async_client.post("/auth/jwt/login", data=login_data)
        assert login_response.status_code == 200
        
        login_result = login_response.json()
        assert "access_token" in login_result
        assert "token_type" in login_result
        
        # Step 3: Use token to access protected endpoint
        token = login_result["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Test /users/me endpoint with token
        me_response = await async_client.get("/users/me", headers=headers)
        assert me_response.status_code == 200
        
        me_data = me_response.json()
        assert me_data["email"] == user_data["email"]
        assert me_data["username"] == user_data["username"]
        assert me_data["is_active"] is True
    
    @pytest.mark.asyncio
    async def test_jwt_protected_bot_endpoint(self, async_client: AsyncClient):
        """Test accessing bot endpoints with JWT token."""
        # Register and login
        user_data = {
            "email": "botuser@example.com",
            "password": "SecurePassword123!",
            "username": "botuser"
        }
        
        register_response = await async_client.post("/auth/register", json=user_data)
        assert register_response.status_code == 201
        
        login_data = {
            "username": user_data["email"],
            "password": user_data["password"]
        }
        
        login_response = await async_client.post("/auth/jwt/login", data=login_data)
        assert login_response.status_code == 200
        
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Test protected endpoint
        protected_response = await async_client.get("/api/bots/protected", headers=headers)
        assert protected_response.status_code == 200
        
        protected_data = protected_response.json()
        assert protected_data["message"] == f"Hello {user_data['email']}"
        assert protected_data["role"] == "user"  # Default role
        assert protected_data["username"] == user_data["username"]
    
    @pytest.mark.asyncio
    async def test_jwt_user_cannot_access_admin_endpoint(self, async_client: AsyncClient):
        """Test that regular user with JWT cannot access admin endpoints."""
        # Register and login as regular user
        user_data = {
            "email": "regularuser@example.com",
            "password": "SecurePassword123!",
            "username": "regularuser"
        }
        
        register_response = await async_client.post("/auth/register", json=user_data)
        assert register_response.status_code == 201
        
        login_data = {
            "username": user_data["email"],
            "password": user_data["password"]
        }
        
        login_response = await async_client.post("/auth/jwt/login", data=login_data)
        assert login_response.status_code == 200
        
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Try to access admin endpoint - should be forbidden
        admin_response = await async_client.get("/api/bots/admin-only", headers=headers)
        assert admin_response.status_code == 403  # Forbidden
    
    @pytest.mark.asyncio
    async def test_jwt_user_cannot_access_moderator_endpoint(self, async_client: AsyncClient):
        """Test that regular user with JWT cannot access moderator endpoints."""
        # Register and login as regular user
        user_data = {
            "email": "normaluser@example.com",
            "password": "SecurePassword123!",
            "username": "normaluser"
        }
        
        register_response = await async_client.post("/auth/register", json=user_data)
        assert register_response.status_code == 201
        
        login_data = {
            "username": user_data["email"],
            "password": user_data["password"]
        }
        
        login_response = await async_client.post("/auth/jwt/login", data=login_data)
        assert login_response.status_code == 200
        
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Try to access moderator endpoint - should be forbidden
        moderator_response = await async_client.get("/api/bots/moderator", headers=headers)
        assert moderator_response.status_code == 403  # Forbidden
    
    @pytest.mark.asyncio
    async def test_jwt_invalid_token_access(self, async_client: AsyncClient):
        """Test that invalid JWT tokens are rejected."""
        invalid_headers = {"Authorization": "Bearer invalid_token_here"}
        
        response = await async_client.get("/users/me", headers=invalid_headers)
        assert response.status_code == 401  # Unauthorized
    
    @pytest.mark.asyncio
    async def test_jwt_token_format(self, async_client: AsyncClient):
        """Test JWT token format and properties."""
        user_data = {
            "email": "tokentest@example.com",
            "password": "SecurePassword123!",
            "username": "tokentest"
        }
        
        register_response = await async_client.post("/auth/register", json=user_data)
        assert register_response.status_code == 201
        
        login_data = {
            "username": user_data["email"],
            "password": user_data["password"]
        }
        
        login_response = await async_client.post("/auth/jwt/login", data=login_data)
        assert login_response.status_code == 200
        
        login_result = login_response.json()
        
        # Check token structure
        assert "access_token" in login_result
        assert "token_type" in login_result
        assert login_result["token_type"] == "bearer"
        
        # JWT tokens should have 3 parts separated by dots
        token = login_result["access_token"]
        token_parts = token.split(".")
        assert len(token_parts) == 3  # header.payload.signature
    
    @pytest.mark.asyncio
    async def test_jwt_logout(self, async_client: AsyncClient):
        """Test JWT logout functionality."""
        # Register and login
        user_data = {
            "email": "logouttest@example.com",
            "password": "SecurePassword123!",
            "username": "logouttest"
        }
        
        register_response = await async_client.post("/auth/register", json=user_data)
        assert register_response.status_code == 201
        
        login_data = {
            "username": user_data["email"],
            "password": user_data["password"]
        }
        
        login_response = await async_client.post("/auth/jwt/login", data=login_data)
        assert login_response.status_code == 200
        
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Logout
        logout_response = await async_client.post("/auth/jwt/logout", headers=headers)
        assert logout_response.status_code == 204  # No Content
        
        # Note: With JWT, the token remains valid until expiry
        # The logout is mainly for client-side cleanup
        # Some implementations may blacklist tokens, but basic JWT doesn't


class TestUserManagementWithJWT:
    """Test user management endpoints with real JWT authentication."""
    
    @pytest.mark.asyncio
    async def test_update_user_profile_with_jwt(self, async_client: AsyncClient):
        """Test updating user profile with JWT token."""
        # Register and login
        user_data = {
            "email": "updatetest@example.com",
            "password": "SecurePassword123!",
            "username": "updatetest"
        }
        
        register_response = await async_client.post("/auth/register", json=user_data)
        assert register_response.status_code == 201
        
        login_data = {
            "username": user_data["email"],
            "password": user_data["password"]
        }
        
        login_response = await async_client.post("/auth/jwt/login", data=login_data)
        assert login_response.status_code == 200
        
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Update profile
        update_data = {
            "username": "updated_username"
        }
        
        update_response = await async_client.patch("/users/me", json=update_data, headers=headers)
        assert update_response.status_code == 200
        
        updated_data = update_response.json()
        assert updated_data["username"] == "updated_username"
        assert updated_data["email"] == user_data["email"]  # Should remain unchanged
