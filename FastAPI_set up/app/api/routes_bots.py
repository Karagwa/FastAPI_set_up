# app/api/routes_bots.py
from fastapi import APIRouter, Depends, HTTPException, status
from typing import Dict, Any
from app.api.dependencies import require_admin, require_moderator_or_admin, get_current_active_user
from app.users.models import User, UserRole
from app.users.schemas import UserPublic

router = APIRouter()


@router.get(
    "/admin-only",
    response_model=Dict[str, Any],
    summary="Admin only endpoint",
    description="This endpoint is only accessible by users with admin role"
)
async def admin_data(user: User = Depends(require_admin())):
    """Admin-only endpoint for sensitive operations"""
    return {
        "message": f"Hello Admin {user.email}",
        "user_id": str(user.id),
        "role": user.role.value,
        "data": "sensitive admin data"
    }


@router.get(
    "/moderator",
    response_model=Dict[str, Any],
    summary="Moderator or Admin endpoint",
    description="This endpoint is accessible by moderators and admins"
)
async def moderator_data(user: User = Depends(require_moderator_or_admin())):
    """Moderator and admin endpoint"""
    return {
        "message": f"Hello {user.role.value.title()} {user.email}",
        "user_id": str(user.id),
        "role": user.role.value,
        "data": "moderator level data"
    }


@router.get(
    "/user-profile",
    response_model=UserPublic,
    summary="Get current user profile",
    description="Get the profile of the currently authenticated user"
)
async def get_user_profile(user: User = Depends(get_current_active_user)):
    """Get current user's profile information"""
    return UserPublic.from_orm(user)


@router.get(
    "/protected",
    response_model=Dict[str, Any],
    summary="Protected endpoint for any authenticated user",
    description="This endpoint requires authentication but no specific role"
)
async def protected_data(user: User = Depends(get_current_active_user)):
    """Protected endpoint for any authenticated user"""
    return {
        "message": f"Hello {user.email}",
        "user_id": str(user.id),
        "role": user.role.value,
        "username": user.username,
        "data": "protected user data"
    }
