#!/usr/bin/env python3
"""
PACT API Test Runner
Run different test suites for the PACT API.
"""
import subprocess
import sys
import os

def run_tests(test_suite):
    """Run specific test suite."""
    test_commands = {
        "core": [
            "pytest", 
            "tests/test_basic.py",
            "tests/test_models.py", 
            "tests/test_config.py",
            "tests/test_dependencies.py",
            "tests/test_schemas.py",
            "tests/test_api.py::TestAPIEndpoints::test_health_check",
            "-v"
        ],
        "api": [
            "pytest",
            "tests/test_api_working.py",
            "tests/test_api_authenticated.py",
            "-v"
        ],
        "models": [
            "pytest", 
            "tests/test_models.py", 
            "-v"
        ],
        "config": [
            "pytest", 
            "tests/test_config.py", 
            "-v"
        ],
        "dependencies": [
            "pytest", 
            "tests/test_dependencies.py", 
            "-v"
        ],
        "schemas": [
            "pytest", 
            "tests/test_schemas.py", 
            "-v"
        ],
        "fast": [
            "pytest", 
            "tests/test_basic.py",
            "-v"
        ],
        "working": [
            "pytest",
            "tests/test_basic.py",
            "tests/test_models.py", 
            "tests/test_config.py",
            "tests/test_dependencies.py",
            "tests/test_schemas.py",
            "tests/test_api_working.py",
            "tests/test_api_authenticated.py",
            "-v"
        ],
        "all": [
            "pytest", 
            "tests/", 
            "-v"
        ]
    }
    
    if test_suite not in test_commands:
        print(f"❌ Unknown test suite: {test_suite}")
        print(f"Available suites: {', '.join(test_commands.keys())}")
        return False
    
    print(f"🧪 Running {test_suite} tests...")
    print("=" * 50)
    
    try:
        result = subprocess.run(test_commands[test_suite], check=True)
        print(f"✅ {test_suite} tests passed!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {test_suite} tests failed with exit code {e.returncode}")
        return False
    except FileNotFoundError:
        print("❌ pytest not found. Make sure you're in the virtual environment.")
        return False

def main():
    """Main test runner."""
    if len(sys.argv) != 2:
        print("Usage: python run_tests.py <test_suite>")
        print("\nAvailable test suites:")
        print("  core        - Core functionality tests (models, config, dependencies, schemas)")
        print("  api         - API endpoint tests (working endpoints + JWT authentication)")
        print("  models      - Database model tests only")
        print("  config      - Configuration tests only")
        print("  dependencies - Role-based access control tests only")
        print("  schemas     - Pydantic schema tests only")
        print("  fast        - Quick basic tests only")
        print("  working     - All working tests (core + api)")
        print("  all         - All tests (including some that may fail)")
        return
    
    test_suite = sys.argv[1].lower()
    success = run_tests(test_suite)
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
