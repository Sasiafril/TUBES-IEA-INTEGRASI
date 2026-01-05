import strawberry
from typing import List, Optional
from datetime import datetime
from database import AsyncSessionLocal
from models import Book as BookModel
from sqlalchemy import select

@strawberry.type
class Book:
    id: int
    isbn: str
    title: str
    author: str
    publisher: Optional[str]
    year: Optional[int]
    description: Optional[str]
    total_copies: int
    available_copies: int
    is_active: bool
    created_at: Optional[datetime]
    updated_at: Optional[datetime]

@strawberry.input
class BookInput:
    isbn: str
    title: str
    author: str
    publisher: Optional[str] = None
    year: Optional[int] = None
    description: Optional[str] = None
    total_copies: int = 1

@strawberry.input
class BookUpdateInput:
    title: Optional[str] = None
    author: Optional[str] = None
    publisher: Optional[str] = None
    year: Optional[int] = None
    description: Optional[str] = None
    total_copies: Optional[int] = None

@strawberry.type
class Query:
    @strawberry.field
    async def books(self) -> List[Book]:
        async with AsyncSessionLocal() as session:
            result = await session.execute(select(BookModel).where(BookModel.is_active == True))
            books = result.scalars().all()
            return [Book(
                id=book.id,
                isbn=book.isbn,
                title=book.title,
                author=book.author,
                publisher=book.publisher,
                year=book.year,
                description=book.description,
                total_copies=book.total_copies,
                available_copies=book.available_copies,
                is_active=book.is_active,
                created_at=book.created_at,
                updated_at=book.updated_at
            ) for book in books]
    
    @strawberry.field
    async def book(self, id: Optional[int] = None, isbn: Optional[str] = None) -> Optional[Book]:
        async with AsyncSessionLocal() as session:
            if id:
                result = await session.execute(select(BookModel).where(BookModel.id == id))
            elif isbn:
                result = await session.execute(select(BookModel).where(BookModel.isbn == isbn))
            else:
                return None
            
            book = result.scalar_one_or_none()
            if book:
                return Book(
                    id=book.id,
                    isbn=book.isbn,
                    title=book.title,
                    author=book.author,
                    publisher=book.publisher,
                    year=book.year,
                    description=book.description,
                    total_copies=book.total_copies,
                    available_copies=book.available_copies,
                    is_active=book.is_active,
                    created_at=book.created_at,
                    updated_at=book.updated_at
                )
            return None

@strawberry.type
class Mutation:
    @strawberry.mutation
    async def create_book(self, book_input: BookInput) -> Book:
        async with AsyncSessionLocal() as session:
            new_book = BookModel(
                isbn=book_input.isbn,
                title=book_input.title,
                author=book_input.author,
                publisher=book_input.publisher,
                year=book_input.year,
                description=book_input.description,
                total_copies=book_input.total_copies,
                available_copies=book_input.total_copies
            )
            session.add(new_book)
            await session.commit()
            await session.refresh(new_book)
            return Book(
                id=new_book.id,
                isbn=new_book.isbn,
                title=new_book.title,
                author=new_book.author,
                publisher=new_book.publisher,
                year=new_book.year,
                description=new_book.description,
                total_copies=new_book.total_copies,
                available_copies=new_book.available_copies,
                is_active=new_book.is_active,
                created_at=new_book.created_at,
                updated_at=new_book.updated_at
            )
    
    @strawberry.mutation
    async def update_book(self, id: int, book_input: BookUpdateInput) -> Optional[Book]:
        async with AsyncSessionLocal() as session:
            result = await session.execute(select(BookModel).where(BookModel.id == id))
            book = result.scalar_one_or_none()
            if not book:
                return None
            
            if book_input.title is not None:
                book.title = book_input.title
            if book_input.author is not None:
                book.author = book_input.author
            if book_input.publisher is not None:
                book.publisher = book_input.publisher
            if book_input.year is not None:
                book.year = book_input.year
            if book_input.description is not None:
                book.description = book_input.description
            if book_input.total_copies is not None:
                # Adjust available copies when total changes
                diff = book_input.total_copies - book.total_copies
                book.total_copies = book_input.total_copies
                book.available_copies = max(0, book.available_copies + diff)
            
            await session.commit()
            await session.refresh(book)
            return Book(
                id=book.id,
                isbn=book.isbn,
                title=book.title,
                author=book.author,
                publisher=book.publisher,
                year=book.year,
                description=book.description,
                total_copies=book.total_copies,
                available_copies=book.available_copies,
                is_active=book.is_active,
                created_at=book.created_at,
                updated_at=book.updated_at
            )
    
    @strawberry.mutation
    async def delete_book(self, id: int) -> bool:
        async with AsyncSessionLocal() as session:
            result = await session.execute(select(BookModel).where(BookModel.id == id))
            book = result.scalar_one_or_none()
            if not book:
                return False
            
            book.is_active = False
            await session.commit()
            return True

    @strawberry.mutation
    async def adjust_available_copies(self, id: int, delta: int) -> Optional[Book]:
        """
        Atomically adjust available copies by delta.
        - delta < 0: borrow/reserve copies
        - delta > 0: return/release copies
        """
        if delta == 0:
            return await self.book(id=id)

        async with AsyncSessionLocal() as session:
            result = await session.execute(select(BookModel).where(BookModel.id == id, BookModel.is_active == True))
            book = result.scalar_one_or_none()
            if not book:
                return None

            new_available = (book.available_copies or 0) + delta
            if new_available < 0:
                raise Exception("Stok buku tidak cukup")
            if new_available > (book.total_copies or 0):
                new_available = book.total_copies or 0

            book.available_copies = new_available
            await session.commit()
            await session.refresh(book)

            return Book(
                id=book.id,
                isbn=book.isbn,
                title=book.title,
                author=book.author,
                publisher=book.publisher,
                year=book.year,
                description=book.description,
                total_copies=book.total_copies,
                available_copies=book.available_copies,
                is_active=book.is_active,
                created_at=book.created_at,
                updated_at=book.updated_at
            )

