from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy.exc import OperationalError
import os
import asyncio
from dotenv import load_dotenv

load_dotenv()

# Convert MySQL URL to async
database_url = os.getenv("DATABASE_URL", "mysql+pymysql://library_user:library_password@localhost:3306/member_db")
async_database_url = database_url.replace("mysql+pymysql://", "mysql+aiomysql://")

engine = create_async_engine(
    async_database_url,
    echo=True,
    future=True,
    pool_pre_ping=True,
    pool_recycle=3600,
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
                from models import Member
                await conn.run_sync(Base.metadata.create_all)

                # -----------------------------
                # Ensure 'role' column exists, then seed initial admin (dev only)
                # -----------------------------
                try:
                    from sqlalchemy import select, or_, text
                    from models import Member, MemberRole

                    # If the members table exists without the role column (existing DB), add it
                    try:
                        col_check = await conn.execute(text("SHOW COLUMNS FROM members LIKE 'role'"))
                        col_found = col_check.fetchone()
                        if not col_found:
                            # Add enum column (safest approach for existing DBs)
                            await conn.execute(text("ALTER TABLE members ADD COLUMN `role` ENUM('admin','member') NOT NULL DEFAULT 'member'"))
                            print("Added 'role' column to members table")
                    except Exception as e:
                        print("Could not check/add 'role' column:", e)

                    admin_member_id = os.getenv("ADMIN_MEMBER_ID", "admin")
                    admin_name = os.getenv("ADMIN_NAME", "Administrator")
                    admin_email = os.getenv("ADMIN_EMAIL", "admin@library.com")
                    admin_phone = os.getenv("ADMIN_PHONE", None)
                    admin_password = os.getenv("ADMIN_PASSWORD", "admin123")  # default password for admin

                    # Try to query existing member; if Unknown column error occurs, add column then retry once
                    retry_once = True
                    try:
                        async with AsyncSessionLocal() as session:
                            q = select(Member).where(
                                or_(Member.member_id == admin_member_id, Member.email == admin_email)
                            )
                            res = await session.execute(q)
                            existing = res.scalars().first()
                    except Exception as e:
                        err = str(e)
                        if 'Unknown column' in err or isinstance(e, OperationalError):
                            try:
                                await conn.execute(text("ALTER TABLE members ADD COLUMN `role` ENUM('admin','member') NOT NULL DEFAULT 'member'"))
                                print("Added 'role' column to members table (retry path)")
                                # retry query once
                                async with AsyncSessionLocal() as session:
                                    q = select(Member).where(
                                        or_(Member.member_id == admin_member_id, Member.email == admin_email)
                                    )
                                    res = await session.execute(q)
                                    existing = res.scalars().first()
                            except Exception as e2:
                                print("Retrying member query failed:", e2)
                                existing = None
                        else:
                            print("Member query failed:", e)
                            existing = None

                    if existing:
                        # Promote to admin if not already
                        try:
                            if getattr(existing, 'role', None) != MemberRole.ADMIN:
                                existing.role = MemberRole.ADMIN
                                # set admin password if provided and not already set
                                if admin_password and (not getattr(existing, 'password_hash', None)):
                                    try:
                                        existing.set_password(admin_password)
                                    except Exception:
                                        pass
                                async with AsyncSessionLocal() as session:
                                    session.add(existing)
                                    await session.commit()
                                print(f"Promoted existing member {existing.member_id} to admin")
                            else:
                                # ensure password set if provided
                                if admin_password and (not getattr(existing, 'password_hash', None)):
                                    try:
                                        existing.set_password(admin_password)
                                        async with AsyncSessionLocal() as session:
                                            session.add(existing)
                                            await session.commit()
                                        print(f"Set password for existing admin {existing.member_id}")
                                    except Exception:
                                        pass
                                print(f"Admin account exists ({existing.member_id})")
                        except Exception:
                            # If role enum mismatch or other error, skip
                            print("Skipped promoting existing member due to error")
                    else:
                        try:
                            async with AsyncSessionLocal() as session:
                                admin = Member(
                                    member_id=admin_member_id,
                                    name=admin_name,
                                    email=admin_email,
                                    phone=admin_phone,
                                    role=MemberRole.ADMIN
                                )
                                # set password if provided
                                if admin_password:
                                    try:
                                        admin.set_password(admin_password)
                                    except Exception:
                                        pass
                                session.add(admin)
                                await session.commit()
                                print(f"Seeded admin member: {admin_member_id} / {admin_email}")
                        except Exception as e3:
                            print("Failed to seed admin member:", e3)
                except Exception as e:
                    print("Admin seeder skipped due to error:", e)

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

