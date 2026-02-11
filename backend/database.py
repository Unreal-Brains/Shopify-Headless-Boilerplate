from sqlmodel import create_engine, SQLModel
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable is not set")

from urllib.parse import urlparse, parse_qs, urlencode, urlunparse

# Ensure async driver is used
if DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://", 1)

# Clean up URL for asyncpg
parsed = urlparse(DATABASE_URL)
qs = parse_qs(parsed.query)
keys_to_remove = ["sslmode", "channel_binding"]
for key in keys_to_remove:
    if key in qs:
        del qs[key]
        
new_query = urlencode(qs, doseq=True)
DATABASE_URL = urlunparse(parsed._replace(query=new_query))

engine = create_async_engine(DATABASE_URL, echo=True, future=True, connect_args={"ssl": "require"})

async def init_db():
    async with engine.begin() as conn:
        # Create tables
        await conn.run_sync(SQLModel.metadata.create_all)

async def get_session() -> AsyncSession:
    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    async with async_session() as session:
        yield session
