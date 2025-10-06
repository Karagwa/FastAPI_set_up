import asyncio
import asyncpg

async def check_tables():
    conn = await asyncpg.connect("postgresql://pact_user:password123@localhost:5432/pact")
    tables = await conn.fetch("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'")
    print("Tables in database:")
    for table in tables:
        print(f"  - {table['table_name']}")
    await conn.close()

if __name__ == "__main__":
    asyncio.run(check_tables())
