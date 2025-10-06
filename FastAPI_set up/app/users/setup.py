# app/users/setup.py
import uuid
from fastapi import Depends
from fastapi_users import FastAPIUsers
from app.users.models import User
from app.users.manager import UserManager
from app.users.database import get_user_db
from app.core.security import auth_backend

async def get_user_manager(user_db=Depends(get_user_db)):
    yield UserManager(user_db)

fastapi_users = FastAPIUsers[User, uuid.UUID](
    get_user_manager,
    [auth_backend],
)

# These are the routers you can import in main.py
current_user = fastapi_users.current_user()
current_active_user = fastapi_users.current_user(active=True)
current_superuser = fastapi_users.current_user(active=True, superuser=True)
