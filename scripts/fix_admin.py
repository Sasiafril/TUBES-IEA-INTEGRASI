#!/usr/bin/env python3
"""Quick script to fix admin account"""
import sys
import os
sys.path.insert(0, '/app')

import asyncio
from database import AsyncSessionLocal
from models import Member, MemberRole, MemberStatus
from sqlalchemy import select

async def fix_admin():
    async with AsyncSessionLocal() as session:
        # Find admin by member_id 'admin' or 'ADMIN'
        result = await session.execute(
            select(Member).where(
                (Member.member_id == 'admin') | (Member.member_id == 'ADMIN')
            )
        )
        admin = result.scalars().first()
        
        if admin:
            # Update existing admin
            print(f"Found admin: {admin.member_id}")
            admin.member_id = 'admin'
            admin.set_password('admin123')
            admin.role = MemberRole.ADMIN
            admin.status = MemberStatus.ACTIVE
            admin.is_active = True
            admin.email = 'admin@library.com'
            admin.name = 'Administrator'
            session.add(admin)
            await session.commit()
            print("✓ Updated admin account: member_id='admin', password='admin123'")
        else:
            # Create new admin
            admin = Member(
                member_id='admin',
                name='Administrator',
                email='admin@library.com',
                role=MemberRole.ADMIN,
                status=MemberStatus.ACTIVE,
                is_active=True
            )
            admin.set_password('admin123')
            session.add(admin)
            await session.commit()
            print("✓ Created admin account: member_id='admin', password='admin123'")
        
        print("✓ Admin ready!")
        print("  - Member ID: admin")
        print("  - Password: admin123")

if __name__ == "__main__":
    asyncio.run(fix_admin())

