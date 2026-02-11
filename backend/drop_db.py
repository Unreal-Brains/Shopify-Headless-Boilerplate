import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://", 1)

if "sslmode" in DATABASE_URL:
    # Remove sslmode for asyncpg
    from urllib.parse import urlparse, urlunparse, parse_qs, urlencode
    u = urlparse(DATABASE_URL)
    query = parse_qs(u.query)
    query.pop('sslmode', None)
    query.pop('channel_binding', None)
    u = u._replace(query=urlencode(query, doseq=True))
    DATABASE_URL = urlunparse(u)

async def drop_tables():
    engine = create_async_engine(DATABASE_URL, connect_args={"ssl": "require"})
    async with engine.begin() as conn:
        await conn.execute(text("DROP TABLE IF EXISTS product;"))
        await conn.execute(text("DROP TABLE IF EXISTS shop;"))
    print("Tables product and shop dropped.")
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(drop_tables())
