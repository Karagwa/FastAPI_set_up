# app/users/manager.py
import uuid
from typing import Any
from fastapi_users import BaseUserManager, InvalidID
from app.users.models import User
from app.core.config import settings

SECRET = settings.SECRET_KEY

class UserManager(BaseUserManager[User, uuid.UUID]):
    reset_password_token_secret = SECRET
    verification_token_secret = SECRET

    def parse_id(self, value: Any) -> uuid.UUID:
        """Parse a value into a UUID."""
        try:
            return uuid.UUID(str(value))
        except ValueError:
            raise InvalidID()

    async def on_after_register(self, user: User, request=None):
        print(f"User {user.email} has registered.")

    async def on_after_forgot_password(self, user: User, token: str, request=None):
        print(f"User {user.email} requested password reset.")
