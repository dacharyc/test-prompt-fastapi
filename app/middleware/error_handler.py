from fastapi import Request
from fastapi.responses import JSONResponse
from pymongo.errors import DuplicateKeyError
from bson.errors import InvalidId
import logging

logger = logging.getLogger(__name__)


async def mongodb_duplicate_key_error_handler(request: Request, exc: DuplicateKeyError):
    """Handle MongoDB duplicate key errors"""
    field_name = "field"
    if hasattr(exc, 'details') and exc.details:
        key_pattern = exc.details.get('keyPattern', {})
        if key_pattern:
            field_name = list(key_pattern.keys())[0]

    return JSONResponse(
        status_code=400,
        content={"detail": f"Duplicate value for field: {field_name}"}
    )


async def mongodb_invalid_id_handler(request: Request, exc: InvalidId):
    """Handle MongoDB invalid ObjectId errors"""
    return JSONResponse(
        status_code=400,
        content={"detail": "Invalid ID format"}
    )


async def general_exception_handler(request: Request, exc: Exception):
    """Handle unexpected exceptions"""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )

