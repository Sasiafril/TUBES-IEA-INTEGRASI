import strawberry
from typing import List, Optional
from datetime import datetime
from database import AsyncSessionLocal
from models import Return as ReturnModel, ReturnStatus
from sqlalchemy import select
from service_client import get_borrowing, update_borrowing_status, update_book_availability
import uuid

@strawberry.type
class Return:
    id: int
    return_id: str
    borrowing_id: str
    book_id: int
    member_id: str
    return_date: datetime
    due_date: datetime
    is_late: bool
    days_late: int
    status: str
    is_active: bool
    created_at: Optional[datetime]
    updated_at: Optional[datetime]

@strawberry.input
class ReturnInput:
    borrowing_id: str

@strawberry.type
class Query:
    @strawberry.field
    async def returns(self, member_id: Optional[str] = None) -> List[Return]:
        async with AsyncSessionLocal() as session:
            if member_id:
                result = await session.execute(
                    select(ReturnModel).where(
                        ReturnModel.member_id == member_id,
                        ReturnModel.is_active == True
                    )
                )
            else:
                result = await session.execute(
                    select(ReturnModel).where(ReturnModel.is_active == True)
                )
            returns = result.scalars().all()
            return [Return(
                id=ret.id,
                return_id=ret.return_id,
                borrowing_id=ret.borrowing_id,
                book_id=ret.book_id,
                member_id=ret.member_id,
                return_date=ret.return_date,
                due_date=ret.due_date,
                is_late=ret.is_late,
                days_late=ret.days_late,
                status=ret.status.value,
                is_active=ret.is_active,
                created_at=ret.created_at,
                updated_at=ret.updated_at
            ) for ret in returns]
    
    @strawberry.field
    async def return_item(self, id: Optional[int] = None, return_id: Optional[str] = None) -> Optional[Return]:
        async with AsyncSessionLocal() as session:
            if id:
                result = await session.execute(select(ReturnModel).where(ReturnModel.id == id))
            elif return_id:
                result = await session.execute(select(ReturnModel).where(ReturnModel.return_id == return_id))
            else:
                return None
            
            ret = result.scalar_one_or_none()
            if ret:
                return Return(
                    id=ret.id,
                    return_id=ret.return_id,
                    borrowing_id=ret.borrowing_id,
                    book_id=ret.book_id,
                    member_id=ret.member_id,
                    return_date=ret.return_date,
                    due_date=ret.due_date,
                    is_late=ret.is_late,
                    days_late=ret.days_late,
                    status=ret.status.value,
                    is_active=ret.is_active,
                    created_at=ret.created_at,
                    updated_at=ret.updated_at
                )
            return None

@strawberry.type
class Mutation:
    @strawberry.mutation
    async def create_return(self, return_input: ReturnInput) -> Optional[Return]:
        # Get borrowing information
        borrowing = await get_borrowing(return_input.borrowing_id)
        if not borrowing:
            raise Exception("Data peminjaman tidak ditemukan")
        
        # Handle both camelCase and snake_case
        borrowing_status = borrowing.get("status") or borrowing.get("Status") or ""
        if borrowing_status.lower() == "returned":
            raise Exception("Buku sudah dikembalikan sebelumnya")
        
        # Check if late
        from datetime import datetime, timezone
        return_date = datetime.now(timezone.utc)
        due_date_str = borrowing.get("dueDate") or borrowing.get("due_date")
        
        # Parse due_date and ensure it's timezone-aware
        if due_date_str:
            try:
                # Try parsing as ISO format
                if isinstance(due_date_str, str):
                    # Handle different datetime formats
                    if 'Z' in due_date_str:
                        due_date = datetime.fromisoformat(due_date_str.replace('Z', '+00:00'))
                    elif '+' in due_date_str or due_date_str.endswith('UTC'):
                        due_date = datetime.fromisoformat(due_date_str.replace('UTC', '+00:00'))
                    else:
                        # If no timezone info, assume UTC
                        due_date = datetime.fromisoformat(due_date_str)
                        if due_date.tzinfo is None:
                            due_date = due_date.replace(tzinfo=timezone.utc)
                else:
                    # If it's already a datetime object
                    due_date = due_date_str
                    if due_date.tzinfo is None:
                        due_date = due_date.replace(tzinfo=timezone.utc)
            except (ValueError, AttributeError) as e:
                print(f"Error parsing due_date: {e}, using return_date")
                due_date = return_date
        else:
            due_date = return_date
        
        # Ensure both datetimes are timezone-aware
        if return_date.tzinfo is None:
            return_date = return_date.replace(tzinfo=timezone.utc)
        if due_date.tzinfo is None:
            due_date = due_date.replace(tzinfo=timezone.utc)
        
        is_late = return_date > due_date
        days_late = 0
        if is_late:
            days_late = (return_date - due_date).days
        
        # Extract IDs (handle both camelCase/snake_case from borrowing service)
        book_id = borrowing.get("bookId") or borrowing.get("book_id") or 0
        member_id = borrowing.get("memberId") or borrowing.get("member_id") or ""

        # Update borrowing status (borrowing service) and increase book availability (book service)
        updated = await update_borrowing_status(return_input.borrowing_id)
        if not updated:
            raise Exception("Gagal update status peminjaman (borrowing service)")

        updated_book = await update_book_availability(book_id, increase=True)
        if not updated_book:
            raise Exception("Gagal menambah stok buku (book service)")

        async with AsyncSessionLocal() as session:
            return_id = f"RET-{uuid.uuid4().hex[:8].upper()}"

            new_return = ReturnModel(
                return_id=return_id,
                borrowing_id=return_input.borrowing_id,
                book_id=book_id,
                member_id=member_id,
                return_date=return_date,
                due_date=due_date,
                is_late=is_late,
                days_late=days_late,
                status=ReturnStatus.RETURNED_LATE if is_late else ReturnStatus.RETURNED_ON_TIME
            )
            session.add(new_return)
            await session.commit()
            await session.refresh(new_return)

            return Return(
                id=new_return.id,
                return_id=new_return.return_id,
                borrowing_id=new_return.borrowing_id,
                book_id=new_return.book_id,
                member_id=new_return.member_id,
                return_date=new_return.return_date,
                due_date=new_return.due_date,
                is_late=new_return.is_late,
                days_late=new_return.days_late,
                status=new_return.status.value,
                is_active=new_return.is_active,
                created_at=new_return.created_at,
                updated_at=new_return.updated_at
            )

