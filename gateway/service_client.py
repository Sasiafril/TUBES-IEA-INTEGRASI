import httpx
import os
from dotenv import load_dotenv
from typing import Optional, Dict, Any

load_dotenv()

BOOK_SERVICE_URL = os.getenv("BOOK_SERVICE_URL", "http://localhost:8001")
MEMBER_SERVICE_URL = os.getenv("MEMBER_SERVICE_URL", "http://localhost:8002")
BORROWING_SERVICE_URL = os.getenv("BORROWING_SERVICE_URL", "http://localhost:8003")
RETURN_SERVICE_URL = os.getenv("RETURN_SERVICE_URL", "http://localhost:8004")

async def execute_graphql_query(service_url: str, query: str, variables: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Execute GraphQL query to a service"""
    async with httpx.AsyncClient(timeout=30.0) as client:
        payload = {"query": query}
        if variables:
            payload["variables"] = variables
        
        try:
            response = await client.post(f"{service_url}/graphql", json=payload)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            return {"errors": [{"message": str(e)}]}

async def execute_graphql_mutation(service_url: str, mutation: str, variables: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Execute GraphQL mutation to a service"""
    return await execute_graphql_query(service_url, mutation, variables)

