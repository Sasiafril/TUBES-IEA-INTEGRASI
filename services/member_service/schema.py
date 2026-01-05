import strawberry
from typing import List, Optional
from datetime import datetime, date
from database import AsyncSessionLocal
from models import Member as MemberModel, MemberStatus, MemberRole
from sqlalchemy import select

@strawberry.type
class Member:
    id: int
    member_id: str
    name: str
    email: str
    phone: Optional[str]
    address: Optional[str]
    date_of_birth: Optional[date]
    status: str
    role: str
    registration_date: Optional[datetime]
    is_active: bool
    created_at: Optional[datetime]
    updated_at: Optional[datetime]

@strawberry.input
class MemberInput:
    member_id: str
    name: str
    email: str
    password: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    date_of_birth: Optional[date] = None

@strawberry.input
class MemberUpdateInput:
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    date_of_birth: Optional[date] = None
    status: Optional[str] = None
    role: Optional[str] = None
    password: Optional[str] = None  # Add password update support

@strawberry.type
class Query:
    @strawberry.field
    async def members(self) -> List[Member]:
        async with AsyncSessionLocal() as session:
            result = await session.execute(select(MemberModel).where(MemberModel.is_active == True))
            members = result.scalars().all()
            return [Member(
                id=member.id,
                member_id=member.member_id,
                name=member.name,
                email=member.email,
                phone=member.phone,
                address=member.address,
                date_of_birth=member.date_of_birth,
                status=member.status.value,
                role=member.role.value if hasattr(member, 'role') and member.role is not None else 'member',
                registration_date=member.registration_date,
                is_active=member.is_active,
                created_at=member.created_at,
                updated_at=member.updated_at
            ) for member in members]
    
    @strawberry.field
    async def member(self, id: Optional[int] = None, member_id: Optional[str] = None, email: Optional[str] = None) -> Optional[Member]:
        async with AsyncSessionLocal() as session:
            if id:
                result = await session.execute(select(MemberModel).where(MemberModel.id == id))
            elif member_id:
                result = await session.execute(select(MemberModel).where(MemberModel.member_id == member_id))
            elif email:
                result = await session.execute(select(MemberModel).where(MemberModel.email == email))
            else:
                return None
            
            member = result.scalar_one_or_none()
            if member:
                return Member(
                    id=member.id,
                    member_id=member.member_id,
                    name=member.name,
                    email=member.email,
                    phone=member.phone,
                    address=member.address,
                    date_of_birth=member.date_of_birth,
                    status=member.status.value,
                    role=member.role.value if hasattr(member, 'role') and member.role is not None else 'member',
                    registration_date=member.registration_date,
                    is_active=member.is_active,
                    created_at=member.created_at,
                    updated_at=member.updated_at
                )
            return None
    
    @strawberry.field
    async def validate_member(self, member_id: str) -> bool:
        """Validate if member exists and is active"""
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(MemberModel).where(
                    MemberModel.member_id == member_id,
                    MemberModel.is_active == True,
                    MemberModel.status == MemberStatus.ACTIVE
                )
            )
            member = result.scalar_one_or_none()
            return member is not None

@strawberry.type
class Mutation:
    @strawberry.mutation
    async def create_member(self, member_input: MemberInput) -> Member:
        async with AsyncSessionLocal() as session:
            new_member = MemberModel(
                member_id=member_input.member_id,
                name=member_input.name,
                email=member_input.email,
                phone=member_input.phone,
                address=member_input.address,
                date_of_birth=member_input.date_of_birth,
                status=MemberStatus.ACTIVE,
                role=MemberRole.MEMBER
            )
            # set password if provided (stores hashed password)
            if member_input.password:
                try:
                    new_member.set_password(member_input.password)
                except Exception:
                    # If hashing fails, continue without password (shouldn't happen in normal cases)
                    pass

            session.add(new_member)
            await session.commit()
            await session.refresh(new_member)
            return Member(
                id=new_member.id,
                member_id=new_member.member_id,
                name=new_member.name,
                email=new_member.email,
                phone=new_member.phone,
                address=new_member.address,
                date_of_birth=new_member.date_of_birth,
                status=new_member.status.value,
                role=new_member.role.value if hasattr(new_member, 'role') and new_member.role is not None else 'member',
                registration_date=new_member.registration_date,
                is_active=new_member.is_active,
                created_at=new_member.created_at,
                updated_at=new_member.updated_at
            )

    @strawberry.mutation
    async def sign_in(self, member_id: str, password: str) -> Member:
        """Authenticate a member by member_id + password and return member info on success."""
        async with AsyncSessionLocal() as session:
            result = await session.execute(select(MemberModel).where(MemberModel.member_id == member_id))
            member = result.scalar_one_or_none()
            if not member:
                raise Exception("Invalid member ID or password")
            if not member.verify_password(password):
                raise Exception("Invalid member ID or password")
            return Member(
                id=member.id,
                member_id=member.member_id,
                name=member.name,
                email=member.email,
                phone=member.phone,
                address=member.address,
                date_of_birth=member.date_of_birth,
                status=member.status.value,
                role=member.role.value if hasattr(member, 'role') and member.role is not None else 'member',
                registration_date=member.registration_date,
                is_active=member.is_active,
                created_at=member.created_at,
                updated_at=member.updated_at
            )
    
    @strawberry.mutation
    async def update_member(self, id: int, member_input: MemberUpdateInput) -> Optional[Member]:
        async with AsyncSessionLocal() as session:
            result = await session.execute(select(MemberModel).where(MemberModel.id == id))
            member = result.scalar_one_or_none()
            if not member:
                return None
            
            if member_input.name is not None:
                member.name = member_input.name
            if member_input.email is not None:
                member.email = member_input.email
            if member_input.phone is not None:
                member.phone = member_input.phone
            if member_input.address is not None:
                member.address = member_input.address
            if member_input.date_of_birth is not None:
                member.date_of_birth = member_input.date_of_birth
            if member_input.status is not None:
                member.status = MemberStatus(member_input.status)
            if member_input.role is not None:
                member.role = MemberRole(member_input.role)
            if member_input.password is not None:
                member.set_password(member_input.password)
            
            await session.commit()
            await session.refresh(member)
            return Member(
                id=member.id,
                member_id=member.member_id,
                name=member.name,
                email=member.email,
                phone=member.phone,
                address=member.address,
                date_of_birth=member.date_of_birth,
                status=member.status.value,
                role=member.role.value if hasattr(member, 'role') and member.role is not None else 'member',
                registration_date=member.registration_date,
                is_active=member.is_active,
                created_at=member.created_at,
                updated_at=member.updated_at
            )
    
    @strawberry.mutation
    async def delete_member(self, id: int) -> bool:
        async with AsyncSessionLocal() as session:
            result = await session.execute(select(MemberModel).where(MemberModel.id == id))
            member = result.scalar_one_or_none()
            if not member:
                return False
            
            member.is_active = False
            member.status = MemberStatus.INACTIVE
            await session.commit()
            return True

    @strawberry.mutation
    async def set_member_role(self, id: int, role: str) -> Optional[Member]:
        """Set a member's role (admin|member). Note: backend currently trusts caller; enforce via auth in future."""
        async with AsyncSessionLocal() as session:
            result = await session.execute(select(MemberModel).where(MemberModel.id == id))
            member = result.scalar_one_or_none()
            if not member:
                return None
            try:
                member.role = MemberRole(role)
            except Exception:
                # invalid role string
                return None
            await session.commit()
            await session.refresh(member)
            return Member(
                id=member.id,
                member_id=member.member_id,
                name=member.name,
                email=member.email,
                phone=member.phone,
                address=member.address,
                date_of_birth=member.date_of_birth,
                status=member.status.value,
                role=member.role.value if hasattr(member, 'role') and member.role is not None else 'member',
                registration_date=member.registration_date,
                is_active=member.is_active,
                created_at=member.created_at,
                updated_at=member.updated_at
            )

