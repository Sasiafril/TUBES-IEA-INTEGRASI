from sqlalchemy import Column, Integer, String, Boolean, DateTime, Date, Enum as SQLEnum
from sqlalchemy.sql import func
from database import Base
from passlib.context import CryptContext
import enum

# Password hashing context - prefer pbkdf2_sha256 as it avoids needing bcrypt C-extension in some environments
pwd_context = CryptContext(schemes=["pbkdf2_sha256", "bcrypt"], deprecated="auto")

class MemberStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"

class MemberRole(str, enum.Enum):
    ADMIN = "admin"
    MEMBER = "member"

class Member(Base):
    __tablename__ = "members"
    
    id = Column(Integer, primary_key=True, index=True)
    member_id = Column(String(20), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    phone = Column(String(20))
    address = Column(String(500))
    date_of_birth = Column(Date)
    status = Column(SQLEnum(MemberStatus), default=MemberStatus.ACTIVE)
    role = Column(SQLEnum(MemberRole), default=MemberRole.MEMBER)
    # password_hash stores bcrypt-hashed password; nullable for legacy accounts
    password_hash = Column(String(255), nullable=True)
    registration_date = Column(DateTime(timezone=True), server_default=func.now())
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def set_password(self, password: str):
        """Hash and set a password for this member."""
        self.password_hash = pwd_context.hash(password)

    def verify_password(self, password: str) -> bool:
        """Verify a plaintext password against the stored hash."""
        if not self.password_hash:
            return False
        return pwd_context.verify(password, self.password_hash)

