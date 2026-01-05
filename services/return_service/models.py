from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum as SQLEnum
from sqlalchemy.sql import func
from database import Base
import enum

class ReturnStatus(str, enum.Enum):
    RETURNED_ON_TIME = "returned_on_time"
    RETURNED_LATE = "returned_late"

class Return(Base):
    __tablename__ = "returns"
    
    id = Column(Integer, primary_key=True, index=True)
    return_id = Column(String(50), unique=True, index=True, nullable=False)
    borrowing_id = Column(String(50), nullable=False, index=True)
    book_id = Column(Integer, nullable=False, index=True)
    member_id = Column(String(20), nullable=False, index=True)
    return_date = Column(DateTime(timezone=True), server_default=func.now())
    due_date = Column(DateTime(timezone=True), nullable=False)
    is_late = Column(Boolean, default=False)
    days_late = Column(Integer, default=0)
    status = Column(SQLEnum(ReturnStatus), default=ReturnStatus.RETURNED_ON_TIME)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

