import httpx
import os
from dotenv import load_dotenv

load_dotenv()

BOOK_SERVICE_URL = os.getenv("BOOK_SERVICE_URL", "http://localhost:8001")
MEMBER_SERVICE_URL = os.getenv("MEMBER_SERVICE_URL", "http://localhost:8002")

async def check_book_availability(book_id: int) -> dict:
    """Check if book is available for borrowing"""
    async with httpx.AsyncClient() as client:
        query = """
        query GetBook($id: Int!) {
            book(id: $id) {
                id
                availableCopies
                isActive
            }
        }
        """
        variables = {"id": book_id}
        response = await client.post(
            f"{BOOK_SERVICE_URL}/graphql",
            json={"query": query, "variables": variables}
        )
        if response.status_code == 200:
            data = response.json()
            if data.get("data", {}).get("book"):
                return data["data"]["book"]
        return None

async def update_book_availability(book_id: int, decrease: bool = True) -> bool:
    """Update book available copies"""
    async with httpx.AsyncClient() as client:
        delta = -1 if decrease else 1
        mutation = """
        mutation AdjustAvailableCopies($id: Int!, $delta: Int!) {
            adjustAvailableCopies(id: $id, delta: $delta) {
                id
                availableCopies
                totalCopies
            }
        }
        """
        variables = {"id": book_id, "delta": delta}
        response = await client.post(
            f"{BOOK_SERVICE_URL}/graphql",
            json={"query": mutation, "variables": variables},
            timeout=10.0,
        )
        if response.status_code != 200:
            return False
        payload = response.json()
        if payload.get("errors"):
            return False
        return payload.get("data", {}).get("adjustAvailableCopies") is not None

async def validate_member(member_id: str) -> bool:
    """Validate if member exists and is active"""
    async with httpx.AsyncClient() as client:
        query = """
        query ValidateMember($memberId: String!) {
            validateMember(memberId: $memberId)
        }
        """
        variables = {"memberId": member_id}
        response = await client.post(
            f"{MEMBER_SERVICE_URL}/graphql",
            json={"query": query, "variables": variables}
        )
        if response.status_code == 200:
            data = response.json()
            return data.get("data", {}).get("validateMember", False)
        return False

