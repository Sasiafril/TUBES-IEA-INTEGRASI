import strawberry
from typing import List, Optional
from datetime import datetime, timedelta, timezone
from database import AsyncSessionLocal
from models import Borrowing as BorrowingModel, BorrowingStatus
from sqlalchemy import select
from service_client import check_book_availability, validate_member, update_book_availability
import uuid

@strawberry.type
class Borrowing:
    id: int
    borrowing_id: str
    book_id: int
    member_id: str
    borrow_date: datetime
    due_date: datetime
    return_date: Optional[datetime]
    status: str
    is_active: bool
    created_at: Optional[datetime]
    updated_at: Optional[datetime]

@strawberry.input
class BorrowingInput:
    book_id: int
    member_id: str
    due_date: Optional[datetime] = None

@strawberry.type
class Query:
    @strawberry.field
    async def borrowings(self, member_id: Optional[str] = None) -> List[Borrowing]:
        async with AsyncSessionLocal() as session:
            if member_id:
                result = await session.execute(
                    select(BorrowingModel).where(
                        BorrowingModel.member_id == member_id,
                        BorrowingModel.is_active == True
                    )
                )
            else:
                result = await session.execute(
                    select(BorrowingModel).where(BorrowingModel.is_active == True)
                )
            borrowings = result.scalars().all()
            return [Borrowing(
                id=borrowing.id,
                borrowing_id=borrowing.borrowing_id,
                book_id=borrowing.book_id,
                member_id=borrowing.member_id,
                borrow_date=borrowing.borrow_date,
                due_date=borrowing.due_date,
                return_date=borrowing.return_date,
                status=borrowing.status.value,
                is_active=borrowing.is_active,
                created_at=borrowing.created_at,
                updated_at=borrowing.updated_at
            ) for borrowing in borrowings]
    
    @strawberry.field
    async def borrowing(self, id: Optional[int] = None, borrowing_id: Optional[str] = None) -> Optional[Borrowing]:
        async with AsyncSessionLocal() as session:
            if id:
                result = await session.execute(select(BorrowingModel).where(BorrowingModel.id == id))
            elif borrowing_id:
                result = await session.execute(select(BorrowingModel).where(BorrowingModel.borrowing_id == borrowing_id))
            else:
                return None
            
            borrowing = result.scalar_one_or_none()
            if borrowing:
                return Borrowing(
                    id=borrowing.id,
                    borrowing_id=borrowing.borrowing_id,
                    book_id=borrowing.book_id,
                    member_id=borrowing.member_id,
                    borrow_date=borrowing.borrow_date,
                    due_date=borrowing.due_date,
                    return_date=borrowing.return_date,
                    status=borrowing.status.value,
                    is_active=borrowing.is_active,
                    created_at=borrowing.created_at,
                    updated_at=borrowing.updated_at
                )
            return None

@strawberry.type
class Mutation:
    @strawberry.mutation
    async def create_borrowing(self, borrowing_input: BorrowingInput) -> Optional[Borrowing]:
        # Validate member
        is_valid_member = await validate_member(borrowing_input.member_id)
        if not is_valid_member:
            raise Exception("Member tidak valid atau tidak aktif")
        
        # Check book availability
        book = await check_book_availability(borrowing_input.book_id)
        if not book or not book.get("isActive") or book.get("availableCopies", 0) <= 0:
            raise Exception("Buku tidak tersedia untuk dipinjam")
        
        # Calculate due date (default 7 days from now) and ensure timezone-aware (UTC)
        due_date = borrowing_input.due_date
        if not due_date:
            due_date = datetime.now(timezone.utc) + timedelta(days=7)
        if due_date.tzinfo is None:
            due_date = due_date.replace(tzinfo=timezone.utc)

        # Reserve/decrement available copies in Book Service first (saga step 1)
        reserved = await update_book_availability(borrowing_input.book_id, decrease=True)
        if not reserved:
            raise Exception("Gagal mengurangi stok buku (book service)")

        try:
            async with AsyncSessionLocal() as session:
                borrowing_id = f"BOR-{uuid.uuid4().hex[:8].upper()}"
                new_borrowing = BorrowingModel(
                    borrowing_id=borrowing_id,
                    book_id=borrowing_input.book_id,
                    member_id=borrowing_input.member_id,
                    due_date=due_date,
                    status=BorrowingStatus.BORROWED
                )
                session.add(new_borrowing)
                await session.commit()
                await session.refresh(new_borrowing)

                return Borrowing(
                    id=new_borrowing.id,
                    borrowing_id=new_borrowing.borrowing_id,
                    book_id=new_borrowing.book_id,
                    member_id=new_borrowing.member_id,
                    borrow_date=new_borrowing.borrow_date,
                    due_date=new_borrowing.due_date,
                    return_date=new_borrowing.return_date,
                    status=new_borrowing.status.value,
                    is_active=new_borrowing.is_active,
                    created_at=new_borrowing.created_at,
                    updated_at=new_borrowing.updated_at
                )
        except Exception:
            # Compensate: add back the reserved copy if DB insert fails
            await update_book_availability(borrowing_input.book_id, decrease=False)
            raise

    @strawberry.mutation
    async def return_borrowing(self, borrowing_id: str) -> bool:
        """Mark borrowing as returned and inactive."""
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(BorrowingModel).where(BorrowingModel.borrowing_id == borrowing_id)
            )
            borrowing = result.scalar_one_or_none()
            if not borrowing:
                raise Exception("Data peminjaman tidak ditemukan")

            if borrowing.status == BorrowingStatus.RETURNED or borrowing.is_active is False:
                return True

            borrowing.status = BorrowingStatus.RETURNED
            borrowing.is_active = False
            borrowing.return_date = datetime.now(timezone.utc)

            await session.commit()
            return True

