# tests/test_dependencies.py
"""
Test cases for API dependencies and role-based access control.
"""
import pytest
from unittest.mock import Mock
from fastapi import HTTPException

from app.api.dependencies import require_role, require_roles
from app.users.models import User, UserRole


class TestRoleDependencies:
    """Test cases for role-based access control dependencies."""
    
    @pytest.mark.asyncio
    async def test_require_role_success(self):
        """Test require_role dependency with correct role."""
        # Create mock user with USER role
        mock_user = Mock(spec=User)
        mock_user.role = UserRole.USER
        
        # Create dependency function
        user_role_dependency = require_role(UserRole.USER)
        
        # Should not raise exception
        result = await user_role_dependency(mock_user)
        assert result == mock_user
    
    @pytest.mark.asyncio
    async def test_require_role_failure(self):
        """Test require_role dependency with incorrect role."""
        # Create mock user with USER role
        mock_user = Mock(spec=User)
        mock_user.role = UserRole.USER
        
        # Create dependency function that requires ADMIN
        admin_role_dependency = require_role(UserRole.ADMIN)
        
        # Should raise HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await admin_role_dependency(mock_user)
        
        assert exc_info.value.status_code == 403
        assert "Insufficient permissions" in str(exc_info.value.detail) or "Access denied" in str(exc_info.value.detail)
    
    @pytest.mark.asyncio
    async def test_require_roles_success_single(self):
        """Test require_roles dependency with single allowed role."""
        # Create mock user with ADMIN role
        mock_user = Mock(spec=User)
        mock_user.role = UserRole.ADMIN
        
        # Create dependency function
        admin_role_dependency = require_roles([UserRole.ADMIN])
        
        # Should not raise exception
        result = await admin_role_dependency(mock_user)
        assert result == mock_user
    
    @pytest.mark.asyncio
    async def test_require_roles_success_multiple(self):
        """Test require_roles dependency with multiple allowed roles."""
        # Create mock user with MODERATOR role
        mock_user = Mock(spec=User)
        mock_user.role = UserRole.MODERATOR
        
        # Create dependency function that allows ADMIN or MODERATOR
        mod_admin_dependency = require_roles([UserRole.ADMIN, UserRole.MODERATOR])
        
        # Should not raise exception
        result = await mod_admin_dependency(mock_user)
        assert result == mock_user
    
    @pytest.mark.asyncio
    async def test_require_roles_failure(self):
        """Test require_roles dependency with unauthorized role."""
        # Create mock user with USER role
        mock_user = Mock(spec=User)
        mock_user.role = UserRole.USER
        
        # Create dependency function that requires ADMIN or MODERATOR
        admin_mod_dependency = require_roles([UserRole.ADMIN, UserRole.MODERATOR])
        
        # Should raise HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await admin_mod_dependency(mock_user)
        
        assert exc_info.value.status_code == 403
        assert "Access denied" in str(exc_info.value.detail)
    
    @pytest.mark.asyncio
    async def test_require_role_admin_success(self):
        """Test admin role requirement with admin user."""
        mock_admin = Mock(spec=User)
        mock_admin.role = UserRole.ADMIN
        
        from app.api.dependencies import require_admin
        admin_dependency = require_admin()
        
        result = await admin_dependency(mock_admin)
        assert result == mock_admin
    
    @pytest.mark.asyncio
    async def test_require_role_admin_failure(self):
        """Test admin role requirement with non-admin user."""
        mock_user = Mock(spec=User)
        mock_user.role = UserRole.USER
        
        from app.api.dependencies import require_admin
        admin_dependency = require_admin()
        
        with pytest.raises(HTTPException) as exc_info:
            await admin_dependency(mock_user)
        
        assert exc_info.value.status_code == 403
    
    @pytest.mark.asyncio
    async def test_require_moderator_success(self):
        """Test moderator role requirement with moderator user."""
        mock_moderator = Mock(spec=User)
        mock_moderator.role = UserRole.MODERATOR
        
        from app.api.dependencies import require_moderator_or_admin
        moderator_dependency = require_moderator_or_admin()
        
        result = await moderator_dependency(mock_moderator)
        assert result == mock_moderator
    
    @pytest.mark.asyncio
    async def test_require_moderator_failure(self):
        """Test moderator role requirement with regular user."""
        mock_user = Mock(spec=User)
        mock_user.role = UserRole.USER
        
        from app.api.dependencies import require_moderator_or_admin
        moderator_dependency = require_moderator_or_admin()
        
        with pytest.raises(HTTPException) as exc_info:
            await moderator_dependency(mock_user)
        
        assert exc_info.value.status_code == 403
