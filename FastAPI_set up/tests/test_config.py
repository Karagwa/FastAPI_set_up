# tests/test_config.py
"""
Test cases for application configuration.
"""
import pytest
from unittest.mock import patch
import os

from app.core.config import Settings


class TestSettings:
    """Test cases for application settings."""
    
    def test_default_settings(self):
        """Test settings loaded from .env file."""
        settings = Settings()
        
        # These should be loaded from .env file
        assert settings.APP_NAME is not None
        assert settings.APP_VERSION is not None
        assert settings.DEBUG is not None
        assert settings.DATABASE_URL is not None
        assert settings.SECRET_KEY is not None
        assert len(settings.ALLOWED_HOSTS) > 0
        
        # Verify secret key meets minimum requirements
        assert len(settings.SECRET_KEY) >= 32
    
    def test_database_url_validation(self):
        """Test database URL validation."""
        settings = Settings()
        # Should load from .env file
        assert settings.DATABASE_URL is not None
        assert len(settings.DATABASE_URL) > 0
        assert "localhost" in settings.DATABASE_URL
    
    @patch.dict(os.environ, {"SECRET_KEY": "this_is_a_very_long_test_secret_key_123456789"})
    def test_custom_secret_key(self):
        """Test custom secret key from environment."""
        settings = Settings()
        assert settings.SECRET_KEY == "this_is_a_very_long_test_secret_key_123456789"
    
    @patch.dict(os.environ, {"DEBUG": "true"})
    def test_debug_mode_enabled(self):
        """Test debug mode enabled via environment."""
        settings = Settings()
        assert settings.DEBUG is True
    
    @patch.dict(os.environ, {"DEBUG": "false"})
    def test_debug_mode_disabled(self):
        """Test debug mode disabled via environment."""
        settings = Settings()
        assert settings.DEBUG is False
    
    @patch.dict(os.environ, {"ALLOWED_HOSTS": '["localhost", "127.0.0.1", "example.com"]'})
    def test_custom_allowed_hosts(self):
        """Test custom allowed hosts from environment."""
        settings = Settings()
        expected_hosts = ["localhost", "127.0.0.1", "example.com"]
        assert settings.ALLOWED_HOSTS == expected_hosts
    
    def test_cors_settings(self):
        """Test CORS settings."""
        settings = Settings()
        assert isinstance(settings.CORS_ORIGINS, list)
        assert isinstance(settings.ALLOWED_HOSTS, list)
        
        # Check default CORS settings
        assert "http://localhost:3000" in settings.CORS_ORIGINS
        assert "localhost" in settings.ALLOWED_HOSTS
    
    @patch.dict(os.environ, {"APP_NAME": "Custom PACT API"})
    def test_custom_project_name(self):
        """Test custom project name from environment."""
        settings = Settings()
        assert settings.APP_NAME == "Custom PACT API"
    
    def test_settings_validation(self):
        """Test that settings validation works."""
        # Test that creating Settings doesn't raise validation errors
        try:
            settings = Settings()
            assert settings is not None
        except Exception as e:
            pytest.fail(f"Settings validation failed: {e}")
