#!/usr/bin/env python3
"""
Script untuk membuat akun admin dengan member_id='admin' dan password='admin123'
Usage: python scripts/create_admin.py
Atau: docker exec -it member_service python /app/scripts/create_admin.py
"""

import sys
import os
import asyncio

# Add parent directory to path untuk import
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'services', 'member_service'))

from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select
from models import Member, MemberRole, MemberStatus, Base

# Password hashing context
pwd_context = CryptContext(schemes=["pbkdf2_sha256", "bcrypt"], deprecated="auto")

# Database URL - gunakan environment variable atau default
# Support both Docker internal (mysql:3306) and host (localhost:4000)
database_url = os.getenv("DATABASE_URL")
if not database_url:
    # Try to detect if running inside Docker or on host
    import socket
    try:
        socket.create_connection(("mysql", 3306), timeout=1)
        database_url = "mysql+pymysql://library_user:library_password@mysql:3306/member_db"
    except (socket.error, OSError):
        database_url = "mysql+pymysql://library_user:library_password@localhost:4000/member_db"

async_database_url = database_url.replace("mysql+pymysql://", "mysql+aiomysql://")

engine = create_async_engine(
    async_database_url,
    echo=False,
    future=True,
    pool_pre_ping=True,
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

async def create_admin():
    """Create or update admin account"""
    async with AsyncSessionLocal() as session:
        # Check if admin exists
        result = await session.execute(select(Member).where(Member.member_id == "admin"))
        existing_admin = result.scalar_one_or_none()
        
        if existing_admin:
            # Update existing admin
            print(f"Admin account found: {existing_admin.member_id}")
            existing_admin.role = MemberRole.ADMIN
            existing_admin.status = MemberStatus.ACTIVE
            existing_admin.is_active = True
            existing_admin.set_password("admin123")
            session.add(existing_admin)
            await session.commit()
            print(f"✓ Updated admin account: member_id='admin', password='admin123'")
        else:
            # Create new admin
            admin = Member(
                member_id="admin",
                name="Administrator",
                email="admin@library.com",
                role=MemberRole.ADMIN,
                status=MemberStatus.ACTIVE,
                is_active=True
            )
            admin.set_password("admin123")
            session.add(admin)
            await session.commit()
            await session.refresh(admin)
            print(f"✓ Created admin account: member_id='admin', password='admin123'")
        
        print(f"✓ Admin account ready!")
        print(f"  - Member ID: admin")
        print(f"  - Password: admin123")
        print(f"  - Role: ADMIN")
        print(f"  - Email: admin@library.com")

async def main():
    try:
        await create_admin()
    except Exception as e:
        print(f"✗ Error creating admin: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(main())

