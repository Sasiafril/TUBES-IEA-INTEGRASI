import httpx
import os
from dotenv import load_dotenv

load_dotenv()

BOOK_SERVICE_URL = os.getenv("BOOK_SERVICE_URL", "http://localhost:8001")
BORROWING_SERVICE_URL = os.getenv("BORROWING_SERVICE_URL", "http://localhost:8003")

async def get_borrowing(borrowing_id: str) -> dict:
    """Get borrowing information"""
    async with httpx.AsyncClient() as client:
        query = """
        query GetBorrowing($borrowingId: String!) {
            borrowing(borrowingId: $borrowingId) {
                id
                borrowingId
                bookId
                memberId
                dueDate
                status
            }
        }
        """
        variables = {"borrowingId": borrowing_id}
        response = await client.post(
            f"{BORROWING_SERVICE_URL}/graphql",
            json={"query": query, "variables": variables}
        )
        if response.status_code == 200:
            data = response.json()
            if data.get("data", {}).get("borrowing"):
                return data["data"]["borrowing"]
        return None

async def update_borrowing_status(borrowing_id: str) -> bool:
    """Update borrowing status to returned"""
    async with httpx.AsyncClient() as client:
        mutation = """
        mutation ReturnBorrowing($borrowingId: String!) {
            returnBorrowing(borrowingId: $borrowingId)
        }
        """
        variables = {"borrowingId": borrowing_id}
        response = await client.post(
            f"{BORROWING_SERVICE_URL}/graphql",
            json={"query": mutation, "variables": variables},
            timeout=10.0,
        )
        if response.status_code != 200:
            return False
        payload = response.json()
        if payload.get("errors"):
            return False
        return bool(payload.get("data", {}).get("returnBorrowing"))


async def update_book_availability(book_id: int, increase: bool = True) -> bool:
    """Increase/decrease available copies in Book Service (return -> increase)."""
    async with httpx.AsyncClient() as client:
        delta = 1 if increase else -1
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

