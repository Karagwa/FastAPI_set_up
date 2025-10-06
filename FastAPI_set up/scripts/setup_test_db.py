# scripts/setup_test_db.py
"""
Script to set up the test database for running tests.
"""
import asyncio
import asyncpg
from sqlalchemy.ext.asyncio import create_async_engine

# Database configuration
DB_HOST = "localhost"
DB_PORT = 5432
DB_USER = "pact_user"
DB_PASSWORD = "password123"
DB_NAME = "pact_test"
MAIN_DB = "pact"


async def create_test_database():
    """Create the test database if it doesn't exist."""
    try:
        # Connect to the main database to create test database
        conn = await asyncpg.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=MAIN_DB
        )
        
        # Check if test database exists
        exists = await conn.fetchval(
            "SELECT 1 FROM pg_database WHERE datname = $1", DB_NAME
        )
        
        if not exists:
            # Create test database
            await conn.execute(f'CREATE DATABASE "{DB_NAME}"')
            print(f"✅ Test database '{DB_NAME}' created successfully")
        else:
            print(f"ℹ️ Test database '{DB_NAME}' already exists")
        
        await conn.close()
        
    except Exception as e:
        print(f"❌ Error setting up test database: {e}")
        raise


async def setup_test_schema():
    """Set up the test database schema."""
    try:
        # Import after database creation
        from app.db.session import Base
        
        # Create async engine for test database
        test_engine = create_async_engine(
            f"postgresql+asyncpg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}",
            echo=False
        )
        
        # Create all tables
        async with test_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        
        print("✅ Test database schema created successfully")
        await test_engine.dispose()
        
    except Exception as e:
        print(f"❌ Error setting up test schema: {e}")
        raise


async def main():
    """Main setup function."""
    print("🚀 Setting up test database...")
    await create_test_database()
    await setup_test_schema()
    print("✅ Test database setup complete!")


if __name__ == "__main__":
    asyncio.run(main())
