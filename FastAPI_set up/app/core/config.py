# app/core/config.py
import os
from typing import Optional, Any
from pydantic_settings import BaseSettings
from pydantic import Field, field_validator, ConfigDict


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = Field(
        description="PostgreSQL database URL"
    )
    
    # Security
    SECRET_KEY: str = Field(
        description="Secret key for JWT tokens",
        min_length=32
    )
    
    # JWT Configuration
    JWT_LIFETIME_SECONDS: int = Field(
        default=900, 
        description="JWT token lifetime (15 minutes)"
    )
    REFRESH_LIFETIME_SECONDS: int = Field(
        default=604800, 
        description="Refresh token lifetime (7 days)"
    )
    
    # App Configuration
    APP_NAME: str = Field(
        default="PACT API", 
        description="Application name"
    )
    APP_VERSION: str = Field(
        default="1.0.0", 
        description="Application version"
    )
    DEBUG: bool = Field(
        default=False, 
        description="Debug mode"
    )
    
    # CORS
    ALLOWED_HOSTS: list[str] = Field(
        default=["localhost", "127.0.0.1"], 
        description="Allowed hosts"
    )
    CORS_ORIGINS: list[str] = Field(
        default=["http://localhost:3000"], 
        description="CORS allowed origins"
    )
    
    @field_validator("SECRET_KEY")
    @classmethod
    def validate_secret_key(cls, v: str) -> str:
        if len(v) < 32:
            raise ValueError("SECRET_KEY must be at least 32 characters long")
        return v
    
    @field_validator("ALLOWED_HOSTS", "CORS_ORIGINS", mode="before")
    @classmethod
    def parse_list_from_env(cls, v: Any) -> list[str]:
        """Parse comma-separated strings or JSON arrays from environment variables."""
        if isinstance(v, str):
            # Try to parse as JSON first
            import json
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                # Fall back to comma-separated parsing
                return [item.strip() for item in v.split(",") if item.strip()]
        return v
    
    model_config = ConfigDict(
        env_file=".env",
        case_sensitive=True
    )


settings = Settings()
