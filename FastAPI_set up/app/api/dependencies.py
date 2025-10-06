# app/api/dependencies.py
from typing import List, Optional
from fastapi import Depends, HTTPException, status
from app.users.setup import fastapi_users
from app.users.models import User, UserRole


def require_role(required_role: UserRole):
    """
    Dependency factory that returns a dependency function for a specific role.
    
    Args:
        required_role: The role required to access the endpoint
        
    Returns:
        Dependency function that validates user role
    """
    async def check_role(user: User = Depends(fastapi_users.current_user(active=True))):
        if user.role != required_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required role: {required_role.value}"
            )
        return user
    return check_role


def require_roles(required_roles: List[UserRole]):
    """
    Dependency factory that allows access to users with any of the specified roles.
    
    Args:
        required_roles: List of roles that can access the endpoint
        
    Returns:
        Dependency function that validates user has one of the required roles
    """
    async def check_roles(user: User = Depends(fastapi_users.current_user(active=True))):
        if user.role not in required_roles:
            role_names = [role.value for role in required_roles]
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {', '.join(role_names)}"
            )
        return user
    return check_roles


def require_admin():
    """Shortcut dependency for admin-only endpoints"""
    return require_role(UserRole.ADMIN)


def require_moderator_or_admin():
    """Shortcut dependency for moderator or admin access"""
    return require_roles([UserRole.MODERATOR, UserRole.ADMIN])


async def get_current_user_optional(
    user: Optional[User] = Depends(fastapi_users.current_user(optional=True))
) -> Optional[User]:
    """Get current user if authenticated, None otherwise"""
    return user


async def get_current_active_user(
    user: User = Depends(fastapi_users.current_user(active=True))
) -> User:
    """Get current active user (throws 401 if not authenticated or not active)"""
    return user
