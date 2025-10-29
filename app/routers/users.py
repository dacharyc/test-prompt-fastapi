from fastapi import APIRouter, Depends, HTTPException, Query, Path
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.config.database import get_database
from app.models.user import UserModel
from app.schemas.user import UserCreate, UserUpdate, User
from typing import List

router = APIRouter()


def get_user_model(database: AsyncIOMotorDatabase = Depends(get_database)) -> UserModel:
    """Dependency to get UserModel instance"""
    return UserModel(database)


@router.post("/", response_model=User, status_code=201)
async def create_user(
    user_data: UserCreate,
    user_model: UserModel = Depends(get_user_model)
) -> User:
    """Create a new user"""
    return await user_model.create_user(user_data)


@router.get("/", response_model=List[User])
async def get_users(
    skip: int = Query(0, ge=0, description="Number of users to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of users to return"),
    user_model: UserModel = Depends(get_user_model)
) -> List[User]:
    """Get all users with pagination"""
    return await user_model.get_all_users(skip, limit)


@router.get("/{user_id}", response_model=User)
async def get_user(
    user_id: str = Path(..., pattern="^[0-9a-fA-F]{24}$", description="User ID"),
    user_model: UserModel = Depends(get_user_model)
) -> User:
    """Get a specific user by ID"""
    user = await user_model.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.put("/{user_id}", response_model=User)
async def update_user(
    user_data: UserUpdate,
    user_id: str = Path(..., pattern="^[0-9a-fA-F]{24}$", description="User ID"),
    user_model: UserModel = Depends(get_user_model)
) -> User:
    """Update a specific user"""
    user = await user_model.update_user(user_id, user_data)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.delete("/{user_id}")
async def delete_user(
    user_id: str = Path(..., pattern="^[0-9a-fA-F]{24}$", description="User ID"),
    user_model: UserModel = Depends(get_user_model)
):
    """Delete a specific user"""
    deleted = await user_model.delete_user(user_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "User deleted successfully"}

