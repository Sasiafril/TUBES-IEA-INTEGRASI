from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from strawberry.fastapi import GraphQLRouter
import strawberry
from contextlib import asynccontextmanager
from database import init_db
from schema import Query, Mutation

# Initialize database on startup
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Run DB init and migrations if Alembic is present; init_db remains as a fallback
    try:
        # alembic upgrade handled by container ENTRYPOINT during container start
        await init_db()
    except Exception as e:
        print("Warning: init_db failed during startup:", e)
        # continue - migrations could be in place
    yield

app = FastAPI(title="Member Service", lifespan=lifespan)

# Enable CORS - MUST be before routes
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Handle OPTIONS requests
@app.options("/{full_path:path}")
async def options_handler(full_path: str):
    return JSONResponse(
        content={},
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS",
            "Access-Control-Allow-Headers": "*",
        }
    )

# GraphQL Schema
schema = strawberry.Schema(query=Query, mutation=Mutation)
graphql_app = GraphQLRouter(schema)

app.include_router(graphql_app, prefix="/graphql")

@app.get("/")
async def root():
    return {"service": "Member Service", "status": "running"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

