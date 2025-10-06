# app/users/router.py
from app.users.setup import fastapi_users
from app.core.security import auth_backend
from app.users.schemas import UserRead, UserCreate, UserUpdate

# Get the routers from fastapi_users
auth_router = fastapi_users.get_auth_router(auth_backend)
register_router = fastapi_users.get_register_router(UserRead, UserCreate)
users_router = fastapi_users.get_users_router(UserRead, UserUpdate)
reset_password_router = fastapi_users.get_reset_password_router()

# You can also create a reset password router if needed
# reset_password_router = fastapi_users.get_reset_password_router()
