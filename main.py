import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pymongo.errors import DuplicateKeyError
from bson.errors import InvalidId
from app.config.database import database_manager
from app.config.settings import settings
from app.routers import users
from app.models.user import UserModel
from app.middleware.error_handler import (
    mongodb_duplicate_key_error_handler,
    mongodb_invalid_id_handler,
    general_exception_handler
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await database_manager.connect_to_mongo()

    # Initialize database indexes
    user_model = UserModel(database_manager.get_database())
    await user_model.ensure_indexes()

    logger.info("Application startup complete")
    yield

    # Shutdown
    await database_manager.close_mongo_connection()
    logger.info("Application shutdown complete")


app = FastAPI(
    title="FastAPI MongoDB Application",
    description="A production-ready FastAPI application with MongoDB and PyMongo",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Exception handlers
app.add_exception_handler(DuplicateKeyError, mongodb_duplicate_key_error_handler)
app.add_exception_handler(InvalidId, mongodb_invalid_id_handler)
app.add_exception_handler(Exception, general_exception_handler)

# Include routers
app.include_router(users.router, prefix="/api/v1/users", tags=["users"])


@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Welcome to FastAPI MongoDB Application"}


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        await database_manager.get_database().command("ping")
        return {"status": "healthy", "database": "connected"}
    except Exception:
        return {"status": "unhealthy", "database": "disconnected"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )

