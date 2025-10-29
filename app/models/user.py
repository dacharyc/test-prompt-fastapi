from typing import List, Optional
from bson import ObjectId
from pymongo.errors import DuplicateKeyError
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.schemas.user import UserCreate, UserUpdate, User
from fastapi import HTTPException
from datetime import datetime


class UserModel:
    def __init__(self, database: AsyncIOMotorDatabase):
        self.collection = database.users

    async def ensure_indexes(self):
        """Create database indexes"""
        await self.collection.create_index("email", unique=True)

    async def create_user(self, user_data: UserCreate) -> User:
        """Create a new user"""
        user_dict = user_data.model_dump()
        user_dict["email"] = user_dict["email"].lower().strip()
        user_dict["name"] = user_dict["name"].strip()
        user_dict["created_at"] = datetime.utcnow()
        user_dict["updated_at"] = datetime.utcnow()

        try:
            # Check for duplicate email
            existing_user = await self.collection.find_one({"email": user_dict["email"]})
            if existing_user:
                raise HTTPException(status_code=400, detail="Email already exists")

            result = await self.collection.insert_one(user_dict)
            created_user = await self.collection.find_one({"_id": result.inserted_id})
            return User(**created_user)

        except DuplicateKeyError:
            raise HTTPException(status_code=400, detail="Email already exists")

    async def get_user_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID"""
        if not ObjectId.is_valid(user_id):
            raise HTTPException(status_code=400, detail="Invalid user ID format")

        user = await self.collection.find_one({"_id": ObjectId(user_id)})
        if user:
            return User(**user)
        return None

    async def get_all_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Get all users with pagination"""
        cursor = self.collection.find().skip(skip).limit(limit).sort("created_at", -1)
        users = await cursor.to_list(length=limit)
        return [User(**user) for user in users]

    async def update_user(self, user_id: str, user_data: UserUpdate) -> Optional[User]:
        """Update user by ID"""
        if not ObjectId.is_valid(user_id):
            raise HTTPException(status_code=400, detail="Invalid user ID format")

        # Only update provided fields
        update_data = {k: v for k, v in user_data.model_dump(exclude_unset=True).items() if v is not None}

        if not update_data:
            raise HTTPException(status_code=400, detail="No data provided for update")

        if "email" in update_data:
            update_data["email"] = update_data["email"].lower().strip()
        if "name" in update_data:
            update_data["name"] = update_data["name"].strip()

        update_data["updated_at"] = datetime.utcnow()

        result = await self.collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": update_data}
        )

        if result.matched_count == 0:
            return None

        updated_user = await self.collection.find_one({"_id": ObjectId(user_id)})
        return User(**updated_user)

    async def delete_user(self, user_id: str) -> bool:
        """Delete user by ID"""
        if not ObjectId.is_valid(user_id):
            raise HTTPException(status_code=400, detail="Invalid user ID format")

        result = await self.collection.delete_one({"_id": ObjectId(user_id)})
        return result.deleted_count > 0

