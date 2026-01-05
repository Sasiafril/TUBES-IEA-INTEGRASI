from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy.exc import OperationalError
import os
import asyncio
from dotenv import load_dotenv

load_dotenv()

# Convert MySQL URL to async
database_url = os.getenv("DATABASE_URL", "mysql+pymysql://library_user:library_password@localhost:3306/book_db")
async_database_url = database_url.replace("mysql+pymysql://", "mysql+aiomysql://")

engine = create_async_engine(
    async_database_url,
    echo=True,
    future=True,
    pool_pre_ping=True,  # Verify connections before using them
    pool_recycle=3600,   # Recycle connections after 1 hour
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

Base = declarative_base()

# Session is now accessed directly via AsyncSessionLocal()

async def init_db():
    max_retries = 10
    retry_delay = 2  # seconds
    
    for attempt in range(max_retries):
        try:
            async with engine.begin() as conn:
                from models import Book
                await conn.run_sync(Base.metadata.create_all)
            print("Database initialized successfully")
            return
        except (OperationalError, Exception) as e:
            if attempt < max_retries - 1:
                print(f"Database connection failed (attempt {attempt + 1}/{max_retries}): {e}")
                print(f"Retrying in {retry_delay} seconds...")
                await asyncio.sleep(retry_delay)
            else:
                print(f"Failed to connect to database after {max_retries} attempts: {e}")
                raise

