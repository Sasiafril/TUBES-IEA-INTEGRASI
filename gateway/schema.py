import strawberry
from strawberry.exceptions import GraphQLError
from typing import List, Optional
from service_client import (
    execute_graphql_query,
    execute_graphql_mutation,
    BOOK_SERVICE_URL,
    MEMBER_SERVICE_URL,
    BORROWING_SERVICE_URL,
    RETURN_SERVICE_URL
)

# Book Types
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

@strawberry.input
class BookInput:
    isbn: str
    title: str
    author: str
    publisher: Optional[str] = None
    year: Optional[int] = None
    description: Optional[str] = None
    total_copies: int = 1

# Member Types
@strawberry.type
class Member:
    id: int
    member_id: str
    name: str
    email: str
    phone: Optional[str]
    address: Optional[str]
    role: Optional[str]
    status: str

@strawberry.input
class MemberInput:
    member_id: str
    name: str
    email: str
    password: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None

# Borrowing Types
@strawberry.type
class Borrowing:
    id: int
    borrowing_id: str
    book_id: int
    member_id: str
    borrow_date: str
    due_date: str
    return_date: Optional[str]
    status: str

@strawberry.input
class BorrowingInput:
    book_id: int
    member_id: str
    due_date: Optional[str] = None

# Return Types
@strawberry.type
class Return:
    id: int
    return_id: str
    borrowing_id: str
    book_id: int
    member_id: str
    return_date: str
    due_date: str
    is_late: bool
    days_late: int
    status: str

@strawberry.input
class ReturnInput:
    borrowing_id: str

@strawberry.type
class Query:
    # Book Queries
    @strawberry.field
    async def books(self) -> List[Book]:
        query = """
        query {
            books {
                id
                isbn
                title
                author
                publisher
                year
                description
                totalCopies
                availableCopies
                isActive
            }
        }
        """
        result = await execute_graphql_query(BOOK_SERVICE_URL, query)
        if "errors" in result:
            return []
        books_data = result.get("data", {}).get("books", [])
        if not books_data:
            return []
        
        # Convert camelCase to snake_case for Book type
        converted_books = []
        for book in books_data:
            try:
                converted_books.append(Book(
                    id=book.get("id") or book.get("ID"),
                    isbn=book.get("isbn") or book.get("ISBN", ""),
                    title=book.get("title") or book.get("Title", ""),
                    author=book.get("author") or book.get("Author", ""),
                    publisher=book.get("publisher"),
                    year=book.get("year"),
                    description=book.get("description"),
                    total_copies=book.get("totalCopies") or book.get("total_copies") or 1,
                    available_copies=book.get("availableCopies") or book.get("available_copies") or 1,
                    is_active=book.get("isActive") if "isActive" in book else (book.get("is_active") if "is_active" in book else True)
                ))
            except Exception as e:
                print(f"Error converting book: {e}, book data: {book}")
                continue
        
        return converted_books
    
    @strawberry.field
    async def book(self, id: Optional[int] = None, isbn: Optional[str] = None) -> Optional[Book]:
        if id:
            query = """
            query GetBook($id: Int!) {
                book(id: $id) {
                    id
                    isbn
                    title
                    author
                    publisher
                    year
                    description
                    totalCopies
                    availableCopies
                    isActive
                }
            }
            """
            result = await execute_graphql_query(BOOK_SERVICE_URL, query, {"id": id})
        elif isbn:
            query = """
            query GetBookByIsbn($isbn: String!) {
                book(isbn: $isbn) {
                    id
                    isbn
                    title
                    author
                    publisher
                    year
                    description
                    totalCopies
                    availableCopies
                    isActive
                }
            }
            """
            result = await execute_graphql_query(BOOK_SERVICE_URL, query, {"isbn": isbn})
        else:
            return None
        
        if "errors" in result or not result.get("data", {}).get("book"):
            return None
        book_data = result["data"]["book"]
        # Convert camelCase to snake_case
        return Book(
            id=book_data.get("id"),
            isbn=book_data.get("isbn"),
            title=book_data.get("title"),
            author=book_data.get("author"),
            publisher=book_data.get("publisher"),
            year=book_data.get("year"),
            description=book_data.get("description"),
            total_copies=book_data.get("totalCopies", book_data.get("total_copies", 1)),
            available_copies=book_data.get("availableCopies", book_data.get("available_copies", 1)),
            is_active=book_data.get("isActive", book_data.get("is_active", True))
        )
    
    # Member Queries
    @strawberry.field
    async def members(self) -> List[Member]:
        query = """
        query {
            members {
                id
                memberId
                name
                email
                phone
                address
                status
                role
            }
        }
        """
        result = await execute_graphql_query(MEMBER_SERVICE_URL, query)
        if "errors" in result:
            return []
        members_data = result.get("data", {}).get("members", [])
        if not members_data:
            return []
        
        # Convert camelCase to snake_case for Member type
        converted_members = []
        for member in members_data:
            try:
                converted_members.append(Member(
                    id=member.get("id") or member.get("ID"),
                    member_id=member.get("memberId") or member.get("member_id", ""),
                    name=member.get("name") or member.get("Name", ""),
                    email=member.get("email") or member.get("Email", ""),
                    phone=member.get("phone"),
                    address=member.get("address"),
                    role=member.get("role") or member.get("Role") or 'member',
                    status=member.get("status") or member.get("Status", "active")
                ))
            except Exception as e:
                print(f"Error converting member: {e}, member data: {member}")
                continue
        
        return converted_members
    
    @strawberry.field
    async def member(self, id: Optional[int] = None, member_id: Optional[str] = None) -> Optional[Member]:
        if id:
            query = """
            query GetMember($id: Int!) {
                member(id: $id) {
                    id
                    memberId
                    name
                    email
                    phone
                    address
                    status
                    role
                }
            }
            """
            result = await execute_graphql_query(MEMBER_SERVICE_URL, query, {"id": id})
        elif member_id:
            query = """
            query GetMemberById($memberId: String!) {
                member(memberId: $memberId) {
                    id
                    memberId
                    name
                    email
                    phone
                    address
                    status
                    role
                }
            }
            """
            result = await execute_graphql_query(MEMBER_SERVICE_URL, query, {"memberId": member_id})
        else:
            return None
        
        if "errors" in result or not result.get("data", {}).get("member"):
            return None
        member_data = result["data"]["member"]
        # Convert camelCase to snake_case
        return Member(
            id=member_data.get("id") or member_data.get("ID"),
            member_id=member_data.get("memberId") or member_data.get("member_id", ""),
            name=member_data.get("name") or member_data.get("Name", ""),
            email=member_data.get("email") or member_data.get("Email", ""),
            phone=member_data.get("phone"),
            address=member_data.get("address"),
            role=member_data.get("role") or member_data.get("Role") or 'member',
            status=member_data.get("status") or member_data.get("Status", "active")
        )
    
    # Borrowing Queries
    @strawberry.field
    async def borrowings(self, member_id: Optional[str] = None) -> List[Borrowing]:
        if member_id:
            query = """
            query GetBorrowings($memberId: String!) {
                borrowings(memberId: $memberId) {
                    id
                    borrowingId
                    bookId
                    memberId
                    borrowDate
                    dueDate
                    returnDate
                    status
                }
            }
            """
            result = await execute_graphql_query(BORROWING_SERVICE_URL, query, {"memberId": member_id})
        else:
            query = """
            query {
                borrowings {
                    id
                    borrowingId
                    bookId
                    memberId
                    borrowDate
                    dueDate
                    returnDate
                    status
                }
            }
            """
            result = await execute_graphql_query(BORROWING_SERVICE_URL, query)
        
        if "errors" in result:
            return []
        borrowings_data = result.get("data", {}).get("borrowings", [])
        if not borrowings_data:
            return []
        
        # Convert camelCase to snake_case for Borrowing type
        converted_borrowings = []
        for borrowing in borrowings_data:
            try:
                # Handle datetime conversion
                borrow_date = borrowing.get("borrowDate") or borrowing.get("borrow_date")
                due_date = borrowing.get("dueDate") or borrowing.get("due_date")
                return_date = borrowing.get("returnDate") or borrowing.get("return_date")
                
                # Convert datetime to string if needed
                if borrow_date and not isinstance(borrow_date, str):
                    borrow_date = str(borrow_date)
                if due_date and not isinstance(due_date, str):
                    due_date = str(due_date)
                if return_date and not isinstance(return_date, str):
                    return_date = str(return_date) if return_date else None
                
                converted_borrowings.append(Borrowing(
                    id=borrowing.get("id") or borrowing.get("ID") or 0,
                    borrowing_id=borrowing.get("borrowingId") or borrowing.get("borrowing_id") or "",
                    book_id=borrowing.get("bookId") or borrowing.get("book_id") or 0,
                    member_id=borrowing.get("memberId") or borrowing.get("member_id") or "",
                    borrow_date=borrow_date or "",
                    due_date=due_date or "",
                    return_date=return_date,
                    status=borrowing.get("status") or borrowing.get("Status") or "borrowed"
                ))
            except Exception as e:
                print(f"Error converting borrowing: {e}, borrowing data: {borrowing}")
                import traceback
                traceback.print_exc()
                continue
        
        return converted_borrowings
    
    # Return Queries
    @strawberry.field
    async def returns(self, member_id: Optional[str] = None) -> List[Return]:
        if member_id:
            query = """
            query GetReturns($memberId: String!) {
                returns(memberId: $memberId) {
                    id
                    returnId
                    borrowingId
                    bookId
                    memberId
                    returnDate
                    dueDate
                    isLate
                    daysLate
                    status
                }
            }
            """
            result = await execute_graphql_query(RETURN_SERVICE_URL, query, {"memberId": member_id})
        else:
            query = """
            query {
                returns {
                    id
                    returnId
                    borrowingId
                    bookId
                    memberId
                    returnDate
                    dueDate
                    isLate
                    daysLate
                    status
                }
            }
            """
            result = await execute_graphql_query(RETURN_SERVICE_URL, query)
        
        if "errors" in result:
            return []
        returns_data = result.get("data", {}).get("returns", [])
        if not returns_data:
            return []
        
        # Convert camelCase to snake_case for Return type
        converted_returns = []
        for ret in returns_data:
            try:
                converted_returns.append(Return(
                    id=ret.get("id") or ret.get("ID"),
                    return_id=ret.get("returnId") or ret.get("return_id", ""),
                    borrowing_id=ret.get("borrowingId") or ret.get("borrowing_id", ""),
                    book_id=ret.get("bookId") or ret.get("book_id", 0),
                    member_id=ret.get("memberId") or ret.get("member_id", ""),
                    return_date=ret.get("returnDate") or ret.get("return_date", ""),
                    due_date=ret.get("dueDate") or ret.get("due_date", ""),
                    is_late=ret.get("isLate") if "isLate" in ret else (ret.get("is_late") if "is_late" in ret else False),
                    days_late=ret.get("daysLate") or ret.get("days_late", 0),
                    status=ret.get("status") or ret.get("Status", "returned")
                ))
            except Exception as e:
                print(f"Error converting return: {e}, return data: {ret}")
                continue
        
        return converted_returns

@strawberry.type
class Mutation:
    # Book Mutations
    @strawberry.mutation
    async def create_book(self, book_input: BookInput) -> Optional[Book]:
        mutation = """
        mutation CreateBook($bookInput: BookInput!) {
            createBook(bookInput: $bookInput) {
                id
                isbn
                title
                author
                publisher
                year
                description
                totalCopies
                availableCopies
                isActive
            }
        }
        """
        variables = {
            "bookInput": {
                "isbn": book_input.isbn,
                "title": book_input.title,
                "author": book_input.author,
                "publisher": book_input.publisher,
                "year": book_input.year,
                "description": book_input.description,
                "totalCopies": book_input.total_copies
            }
        }
        result = await execute_graphql_mutation(BOOK_SERVICE_URL, mutation, variables)
        if "errors" in result:
            error_msg = result["errors"][0].get("message", "Unknown error") if result["errors"] else "Unknown error"
            print(f"Error creating book: {error_msg}")
            raise GraphQLError(f"Failed to create book: {error_msg}")
        if not result.get("data", {}).get("createBook"):
            print(f"No createBook in response: {result}")
            raise GraphQLError("Failed to create book: No data returned")
        book_data = result["data"]["createBook"]
        # Convert camelCase to snake_case
        return Book(
            id=book_data.get("id"),
            isbn=book_data.get("isbn"),
            title=book_data.get("title"),
            author=book_data.get("author"),
            publisher=book_data.get("publisher"),
            year=book_data.get("year"),
            description=book_data.get("description"),
            total_copies=book_data.get("totalCopies", book_data.get("total_copies", 1)),
            available_copies=book_data.get("availableCopies", book_data.get("available_copies", 1)),
            is_active=book_data.get("isActive", book_data.get("is_active", True))
        )
    
    # Member Mutations
    @strawberry.mutation
    async def create_member(self, member_input: MemberInput) -> Optional[Member]:
        mutation = """
        mutation CreateMember($memberInput: MemberInput!) {
            createMember(memberInput: $memberInput) {
                id
                memberId
                name
                email
                phone
                address
                status
                role
            }
        }
        """
        variables = {
            "memberInput": {
                "memberId": member_input.member_id,
                "name": member_input.name,
                "email": member_input.email,
                "password": member_input.password,
                "phone": member_input.phone,
                "address": member_input.address
            }
        }
        result = await execute_graphql_mutation(MEMBER_SERVICE_URL, mutation, variables)
        if "errors" in result:
            errors = result.get("errors", [])
            error_message = errors[0].get("message", "Gagal membuat anggota") if errors else "Gagal membuat anggota"
            print(f"Member creation error: {errors}")
            
            # Extract user-friendly error message
            if "Duplicate entry" in error_message:
                if "member_id" in error_message.lower():
                    raise GraphQLError("ID Anggota sudah digunakan. Silakan gunakan ID lain.")
                elif "email" in error_message.lower():
                    raise GraphQLError("Email sudah terdaftar. Silakan gunakan email lain.")
                else:
                    raise GraphQLError("Data sudah ada dalam sistem. Silakan periksa kembali.")
            else:
                raise GraphQLError(error_message)
        
        if not result.get("data", {}).get("createMember"):
            print(f"Member creation failed: {result}")
            raise GraphQLError("Gagal membuat anggota. Response tidak valid dari server.")
        
        member_data = result["data"]["createMember"]
        print(f"Member data received: {member_data}")
        # Convert camelCase to snake_case
        return Member(
            id=member_data.get("id") or member_data.get("ID"),
            member_id=member_data.get("memberId") or member_data.get("member_id", ""),
            name=member_data.get("name") or member_data.get("Name", ""),
            email=member_data.get("email") or member_data.get("Email", ""),
            phone=member_data.get("phone"),
            address=member_data.get("address"),
            role=member_data.get("role") or member_data.get("Role") or 'member',
            status=member_data.get("status") or member_data.get("Status", "active")
        )

    @strawberry.mutation
    async def sign_in(self, member_id: str, password: str) -> Optional[Member]:
        mutation = """
        mutation SignIn($memberId: String!, $password: String!) {
            signIn(memberId: $memberId, password: $password) {
                id
                memberId
                name
                email
                phone
                address
                status
                role
            }
        }
        """
        variables = {"memberId": member_id, "password": password}
        result = await execute_graphql_mutation(MEMBER_SERVICE_URL, mutation, variables)
        if "errors" in result:
            errors = result.get("errors", [])
            error_message = errors[0].get("message", "ID Anggota atau password salah") if errors else "ID Anggota atau password salah"
            print(f"Sign in error: {errors}")
            raise GraphQLError(error_message)
        if not result.get("data", {}).get("signIn"):
            raise GraphQLError("ID Anggota atau password salah")
        member_data = result["data"]["signIn"]
        # Convert camelCase to snake_case
        return Member(
            id=member_data.get("id") or member_data.get("ID"),
            member_id=member_data.get("memberId") or member_data.get("member_id", ""),
            name=member_data.get("name") or member_data.get("Name", ""),
            email=member_data.get("email") or member_data.get("Email", ""),
            phone=member_data.get("phone"),
            address=member_data.get("address"),
            role=member_data.get("role") or member_data.get("Role") or 'member',
            status=member_data.get("status") or member_data.get("Status", "active")
        )

    @strawberry.mutation
    async def set_member_role(self, id: int, role: str) -> Optional[Member]:
        mutation = """
            mutation SetMemberRole($id: Int!, $role: String!) {
                setMemberRole(id: $id, role: $role) {
                    id
                    memberId
                    name
                    email
                    role
                    status
                }
            }
        """
        variables = {"id": id, "role": role}
        result = await execute_graphql_mutation(MEMBER_SERVICE_URL, mutation, variables)
        if "errors" in result or not result.get("data", {}).get("setMemberRole"):
            return None
        member_data = result["data"]["setMemberRole"]
        return Member(
            id=member_data.get("id") or member_data.get("ID"),
            member_id=member_data.get("memberId") or member_data.get("member_id", ""),
            name=member_data.get("name") or member_data.get("Name", ""),
            email=member_data.get("email") or member_data.get("Email", ""),
            role=member_data.get("role") or member_data.get("Role") or 'member',
            phone=member_data.get("phone"),
            address=member_data.get("address"),
            status=member_data.get("status") or member_data.get("Status", "active")
        )
    
    # Borrowing Mutations
    @strawberry.mutation
    async def create_borrowing(self, borrowing_input: BorrowingInput) -> Optional[Borrowing]:
        mutation = """
        mutation CreateBorrowing($borrowingInput: BorrowingInput!) {
            createBorrowing(borrowingInput: $borrowingInput) {
                id
                borrowingId
                bookId
                memberId
                borrowDate
                dueDate
                returnDate
                status
            }
        }
        """
        variables = {
            "borrowingInput": {
                "bookId": borrowing_input.book_id,
                "memberId": borrowing_input.member_id,
                "dueDate": borrowing_input.due_date
            }
        }
        result = await execute_graphql_mutation(BORROWING_SERVICE_URL, mutation, variables)
        if "errors" in result or not result.get("data", {}).get("createBorrowing"):
            return None
        borrowing_data = result["data"]["createBorrowing"]
        print(f"Borrowing data received: {borrowing_data}")
        
        # Convert camelCase to snake_case
        # Handle datetime conversion - GraphQL returns ISO strings
        borrow_date = borrowing_data.get("borrowDate") or borrowing_data.get("borrow_date")
        due_date = borrowing_data.get("dueDate") or borrowing_data.get("due_date")
        return_date = borrowing_data.get("returnDate") or borrowing_data.get("return_date")
        
        # Convert datetime to string if needed
        if borrow_date and not isinstance(borrow_date, str):
            borrow_date = str(borrow_date)
        if due_date and not isinstance(due_date, str):
            due_date = str(due_date)
        if return_date and not isinstance(return_date, str):
            return_date = str(return_date) if return_date else None
        
        return Borrowing(
            id=borrowing_data.get("id") or borrowing_data.get("ID") or 0,
            borrowing_id=borrowing_data.get("borrowingId") or borrowing_data.get("borrowing_id") or "",
            book_id=borrowing_data.get("bookId") or borrowing_data.get("book_id") or 0,
            member_id=borrowing_data.get("memberId") or borrowing_data.get("member_id") or "",
            borrow_date=borrow_date or "",
            due_date=due_date or "",
            return_date=return_date,
            status=borrowing_data.get("status") or borrowing_data.get("Status") or "borrowed"
        )
    
    # Return Mutations
    @strawberry.mutation
    async def create_return(self, return_input: ReturnInput) -> Optional[Return]:
        mutation = """
        mutation CreateReturn($returnInput: ReturnInput!) {
            createReturn(returnInput: $returnInput) {
                id
                returnId
                borrowingId
                bookId
                memberId
                returnDate
                dueDate
                isLate
                daysLate
                status
            }
        }
        """
        variables = {
            "returnInput": {
                "borrowingId": return_input.borrowing_id
            }
        }
        result = await execute_graphql_mutation(RETURN_SERVICE_URL, mutation, variables)
        if "errors" in result or not result.get("data", {}).get("createReturn"):
            print(f"Return mutation error: {result.get('errors', 'No createReturn in response')}")
            return None
        return_data = result["data"]["createReturn"]
        print(f"Return data received: {return_data}")
        
        # Convert camelCase to snake_case
        # Handle datetime conversion
        return_date = return_data.get("returnDate") or return_data.get("return_date")
        due_date = return_data.get("dueDate") or return_data.get("due_date")
        
        # Convert datetime to string if needed
        if return_date and not isinstance(return_date, str):
            return_date = str(return_date)
        if due_date and not isinstance(due_date, str):
            due_date = str(due_date)
        
        # Handle boolean conversion for isLate
        is_late = False
        if "isLate" in return_data:
            is_late = bool(return_data.get("isLate"))
        elif "is_late" in return_data:
            is_late = bool(return_data.get("is_late"))
        
        return Return(
            id=return_data.get("id") or return_data.get("ID") or 0,
            return_id=return_data.get("returnId") or return_data.get("return_id") or "",
            borrowing_id=return_data.get("borrowingId") or return_data.get("borrowing_id") or "",
            book_id=return_data.get("bookId") or return_data.get("book_id") or 0,
            member_id=return_data.get("memberId") or return_data.get("member_id") or "",
            return_date=return_date or "",
            due_date=due_date or "",
            is_late=is_late,
            days_late=return_data.get("daysLate") or return_data.get("days_late") or 0,
            status=return_data.get("status") or return_data.get("Status") or "returned"
        )

