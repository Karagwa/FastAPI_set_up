# PACT API

![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![PostgreSQL](https://img.shields.io/badge/postgres-%23316192.svg?style=for-the-badge&logo=postgresql&logoColor=white)
![SQLite](https://img.shields.io/badge/sqlite-%2307405e.svg?style=for-the-badge&logo=sqlite&logoColor=white)

A robust FastAPI-based REST API that serves as the backend for PACT mobile app and web application. This API provides user management, authentication, role-based access control, and bot operations with comprehensive testing coverage.

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL (for production) or SQLite (for development/testing)
- Virtual environment (recommended)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/PACT-CONSULTANCY/PACT_API.git
cd PACT_API
```

2. **Set up virtual environment**
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Environment setup**
```bash
# Copy and customize environment variables
cp .env.example .env
# Edit .env with your database credentials and secret keys
```

5. **Database setup**
```bash
# Run migrations
alembic upgrade head
```

6. **Start the development server**
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

- **API Documentation**: http://localhost:8000/docs
- **Alternative Documentation**: http://localhost:8000/redoc

## 📁 Project Structure

```
PACT_API/
├── app/                          # Main application package
│   ├── api/                      # API routes and dependencies
│   │   ├── dependencies.py       # Role-based access control functions
│   │   └── routes_bots.py        # Bot-related endpoints
│   ├── core/                     # Core application settings
│   │   ├── config.py             # Configuration and environment variables
│   │   └── security.py           # JWT authentication setup
│   ├── db/                       # Database configuration
│   │   └── session.py            # Database session management
│   ├── users/                    # User management module
│   │   ├── database.py           # User database operations
│   │   ├── manager.py            # User manager with business logic
│   │   ├── models.py             # User database models
│   │   ├── router.py             # FastAPI Users router setup
│   │   ├── schemas.py            # Pydantic schemas for user data
│   │   └── setup.py              # FastAPI Users configuration
│   └── main.py                   # FastAPI application entry point
├── tests/                        # Comprehensive test suite
│   ├── conftest.py               # Test configuration and fixtures
│   ├── test_basic.py             # Basic setup tests
│   ├── test_models.py            # Database model tests
│   ├── test_config.py            # Configuration tests
│   ├── test_dependencies.py      # Role-based access tests
│   ├── test_schemas.py           # Schema validation tests
│   ├── test_api_working.py       # API endpoint tests
│   └── test_api_authenticated.py # JWT authentication tests
├── alembic/                      # Database migrations
├── scripts/                      # Utility scripts
├── requirements.txt              # Python dependencies
├── alembic.ini                   # Alembic configuration
├── pytest.ini                   # Test configuration
├── run_tests.py                  # Test runner script
├── TESTING.md                    # Comprehensive testing documentation
└── README.md                     # This file
```

## 🏗️ Architecture Overview

### Core Components

#### 1. **User Management (`app/users/`)**
- **FastAPI Users Integration**: Complete user authentication system
- **Role-Based Access Control**: USER, MODERATOR, ADMIN roles
- **JWT Authentication**: Secure token-based authentication
- **User Registration & Management**: Complete user lifecycle

#### 2. **API Layer (`app/api/`)**
- **Dependency Injection**: Role-based access control
- **Route Modules**: Organized by feature (bots, etc.)
- **Middleware**: CORS, trusted hosts, request timing

#### 3. **Database Layer (`app/db/`)**
- **SQLAlchemy Async**: Modern async database operations
- **Alembic Migrations**: Version-controlled database changes
- **PostgreSQL Production**: Robust production database
- **SQLite Testing**: Fast, isolated test database

#### 4. **Configuration (`app/core/`)**
- **Environment-based**: Different configs for dev/test/prod
- **Security Settings**: JWT secrets, allowed hosts, CORS
- **Database URLs**: Flexible database configuration

## 🔐 Authentication & Authorization

### JWT Authentication Flow

1. **User Registration**: `POST /auth/register`
2. **User Login**: `POST /auth/jwt/login` → Returns JWT token
3. **Protected Access**: Include `Authorization: Bearer <token>` header
4. **User Logout**: `POST /auth/jwt/logout`

### Role-Based Access Control

```python
from app.api.dependencies import require_admin, require_moderator_or_admin

@router.get("/admin-only")
async def admin_endpoint(user: User = Depends(require_admin())):
    return {"message": "Admin only data"}

@router.get("/moderator-or-admin") 
async def mod_endpoint(user: User = Depends(require_moderator_or_admin())):
    return {"message": "Moderator or admin data"}
```

### Available Roles
- **USER**: Default role, basic access
- **MODERATOR**: Enhanced permissions
- **ADMIN**: Full system access

## 📋 API Endpoints

### Health & Info
- `GET /` - API welcome message
- `GET /health` - Health check endpoint
- `GET /docs` - Interactive API documentation
- `GET /openapi.json` - OpenAPI schema

### Authentication
- `POST /auth/register` - User registration
- `POST /auth/jwt/login` - JWT login
- `POST /auth/jwt/logout` - JWT logout
- `POST /auth/forgot-password` - Password reset request
- `POST /auth/reset-password` - Password reset confirmation

### User Management
- `GET /users/me` - Get current user profile
- `PATCH /users/me` - Update current user profile
- `GET /users/{user_id}` - Get user by ID (admin only)
- `PATCH /users/{user_id}` - Update user by ID (admin only)
- `DELETE /users/{user_id}` - Delete user (admin only)

### Bot Operations
- `GET /api/bots/protected` - Protected endpoint for authenticated users
- `GET /api/bots/user-profile` - Get user profile via bots module
- `GET /api/bots/admin-only` - Admin-only bot operations
- `GET /api/bots/moderator` - Moderator-level bot operations

## 🧪 Testing

The PACT API includes a comprehensive test suite with 57 tests covering all major functionality.

### Test Categories

- **Models**: Database model validation (6 tests)
- **Configuration**: Environment and settings validation (9 tests)
- **Dependencies**: Role-based access control (9 tests)
- **Schemas**: Pydantic data validation (7 tests)
- **API Working**: Endpoint availability and basic functionality (16 tests)
- **API Authentication**: Complete JWT authentication flows (8 tests)
- **Basic Setup**: Environment verification (2 tests)

### Running Tests

```bash
# Run all working tests (57 tests)
python run_tests.py working

# Run API tests only (24 tests)
python run_tests.py api

# Run core backend tests (33 tests)
python run_tests.py core

# Run specific test categories
python run_tests.py models      # Database model tests
python run_tests.py config      # Configuration tests
python run_tests.py schemas     # Schema validation tests
python run_tests.py fast        # Quick basic tests
```

### Test Features
- **SQLite Testing**: Fast, isolated tests without PostgreSQL dependency
- **Real JWT Authentication**: Actual token generation and validation
- **Complete User Flows**: Registration → Login → Protected Access
- **Role-Based Testing**: Admin/moderator/user access validation
- **~6.8 seconds execution**: For full 57-test suite

## 🔧 Development Guide

### Adding New Endpoints

#### 1. Create a New Router Module

Create a new file in `app/api/` for your feature:

```python
# app/api/routes_your_feature.py
from fastapi import APIRouter, Depends, HTTPException
from app.api.dependencies import require_admin, get_current_active_user
from app.users.models import User

router = APIRouter()

@router.get("/")
async def list_items(user: User = Depends(get_current_active_user)):
    """List items for authenticated users."""
    return {"items": [], "user_id": str(user.id)}

@router.post("/")
async def create_item(
    item_data: dict,
    user: User = Depends(get_current_active_user)
):
    """Create a new item."""
    # Your logic here
    return {"message": "Item created", "item_id": "123"}

@router.get("/admin")
async def admin_items(user: User = Depends(require_admin())):
    """Admin-only endpoint."""
    return {"admin_items": [], "admin": user.email}
```

#### 2. Register the Router

Add your router to `app/main.py`:

```python
from app.api.routes_your_feature import router as your_feature_router

app.include_router(
    your_feature_router, 
    prefix="/api/your-feature", 
    tags=["Your Feature"]
)
```

#### 3. Create Database Models (if needed)

Add models in `app/your_feature/models.py`:

```python
from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.db.session import Base
import uuid

class YourModel(Base):
    __tablename__ = "your_models"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    
    # Relationship
    user = relationship("User", back_populates="your_models")
```

#### 4. Create Pydantic Schemas

Add schemas in `app/your_feature/schemas.py`:

```python
from pydantic import BaseModel
from typing import Optional
import uuid

class YourModelCreate(BaseModel):
    name: str

class YourModelUpdate(BaseModel):
    name: Optional[str] = None

class YourModelRead(BaseModel):
    id: uuid.UUID
    name: str
    user_id: uuid.UUID
    
    class Config:
        from_attributes = True
```

#### 5. Create Database Migration

```bash
alembic revision --autogenerate -m "Add your_model table"
alembic upgrade head
```

#### 6. Add Tests

Create test file `tests/test_your_feature.py`:

```python
import pytest
from httpx import AsyncClient
from app.users.models import User

class TestYourFeature:
    @pytest.mark.asyncio
    async def test_create_item(self, async_client: AsyncClient):
        # Register and login user
        user_data = {
            "email": "test@example.com",
            "password": "SecurePass123!",
            "username": "testuser"
        }
        
        register_response = await async_client.post("/auth/register", json=user_data)
        assert register_response.status_code == 201
        
        login_response = await async_client.post("/auth/jwt/login", data={
            "username": user_data["email"],
            "password": user_data["password"]
        })
        assert login_response.status_code == 200
        
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Test your endpoint
        response = await async_client.post(
            "/api/your-feature/", 
            json={"name": "Test Item"},
            headers=headers
        )
        assert response.status_code == 200
        
    @pytest.mark.asyncio
    async def test_unauthorized_access(self, async_client: AsyncClient):
        response = await async_client.get("/api/your-feature/")
        assert response.status_code == 401
```

### Using Dependencies

#### Authentication Dependencies

```python
from app.api.dependencies import (
    get_current_active_user,      # Any authenticated user
    require_admin,                # Admin only
    require_moderator_or_admin,   # Moderator or admin
    require_role,                 # Specific role
    require_roles                 # Multiple roles
)

# Usage examples
@router.get("/protected")
async def protected(user: User = Depends(get_current_active_user)):
    return {"user": user.email}

@router.get("/admin")
async def admin_only(user: User = Depends(require_admin())):
    return {"admin": user.email}

@router.get("/staff")
async def staff_only(user: User = Depends(require_moderator_or_admin())):
    return {"staff": user.email}
```

#### Custom Role Dependencies

```python
from app.api.dependencies import require_role, require_roles
from app.users.models import UserRole

# Single role requirement
@router.get("/user-only")
async def user_endpoint(user: User = Depends(require_role(UserRole.USER))):
    return {"message": "User endpoint"}

# Multiple role options
@router.get("/staff-endpoint")
async def staff_endpoint(
    user: User = Depends(require_roles([UserRole.MODERATOR, UserRole.ADMIN]))
):
    return {"message": "Staff endpoint"}
```

### Database Operations

#### Async Session Usage

```python
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_async_session

@router.get("/items")
async def get_items(
    db: AsyncSession = Depends(get_async_session),
    user: User = Depends(get_current_active_user)
):
    from sqlalchemy import select
    from app.your_feature.models import YourModel
    
    stmt = select(YourModel).where(YourModel.user_id == user.id)
    result = await db.execute(stmt)
    items = result.scalars().all()
    
    return {"items": [item.name for item in items]}
```

## 🚀 Deployment

### Environment Variables

Create a `.env` file with:

```env
# Database
DATABASE_URL=postgresql+asyncpg://user:password@localhost/pact_db

# Security
SECRET_KEY=your-super-secret-key-here
JWT_LIFETIME_SECONDS=3600

# Application
APP_NAME=PACT API
APP_VERSION=1.0.0
DEBUG=false

# CORS
CORS_ORIGINS=["http://localhost:3000", "https://yourfrontend.com"]
ALLOWED_HOSTS=["localhost", "yourapi.com"]
```

### Production Checklist

- [ ] Set `DEBUG=false`
- [ ] Use strong `SECRET_KEY`
- [ ] Configure production database
- [ ] Set up proper CORS origins
- [ ] Configure allowed hosts
- [ ] Set up monitoring
- [ ] Configure logging
- [ ] Set up SSL/TLS

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Make your changes
4. Add tests for new functionality
5. Run the test suite: `python run_tests.py working`
6. Commit your changes: `git commit -am 'Add new feature'`
7. Push to the branch: `git push origin feature/your-feature`
8. Submit a Pull Request

### Code Standards

- Follow PEP 8 style guidelines
- Add type hints to all functions
- Write docstrings for public functions
- Add tests for new functionality
- Ensure all tests pass before submitting PR

## 📚 Additional Resources

- **FastAPI Documentation**: https://fastapi.tiangolo.com/
- **FastAPI Users**: https://fastapi-users.github.io/fastapi-users/
- **SQLAlchemy Async**: https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html
- **Alembic**: https://alembic.sqlalchemy.org/
- **Pydantic**: https://docs.pydantic.dev/

## 📄 License

This project is proprietary to PACT Consultancy. All rights reserved.

## 🆘 Support

For support and questions:
- Create an issue in this repository
- Contact the development team
- Check the documentation in `/docs`

---

**Built with ❤️ by the PACT team**
