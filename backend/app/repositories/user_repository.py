from typing import Optional, List
from datetime import datetime, timedelta
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from app.models.user import User, UserCreate, UserUpdate
from app.models.enums import UserRole, UserStatus
from app.core.database import get_database
from app.core.auth import auth_service


class UserRepository:
    """Repository for user database operations"""
    
    def __init__(self):
        self.collection_name = "users"
    
    async def get_collection(self):
        """Get users collection"""
        db = await get_database()
        return db[self.collection_name]
    
    async def create_user(self, user_data: UserCreate) -> User:
        """Create a new user"""
        collection = await self.get_collection()
        
        # Check if user already exists
        existing_user = await collection.find_one({
            "$or": [
                {"email": user_data.email.lower()},
                {"username": user_data.username.lower()}
            ]
        })
        
        if existing_user:
            if existing_user["email"] == user_data.email.lower():
                raise ValueError("Email already registered")
            else:
                raise ValueError("Username already taken")
        
        # Hash password
        hashed_password = auth_service.get_password_hash(user_data.password)
        
        # Create user document
        user_dict = user_data.model_dump(exclude={"password"})
        user_dict.update({
            "hashed_password": hashed_password,
            "email": user_data.email.lower(),
            "username": user_data.username.lower(),
            "fecha_creacion": datetime.utcnow(),
            "fecha_modificacion": datetime.utcnow(),
            "failed_login_attempts": 0,
            "is_email_verified": False
        })
        
        result = await collection.insert_one(user_dict)
        user_dict["_id"] = result.inserted_id
        
        return User(**user_dict)
    
    async def get_user_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID"""
        collection = await self.get_collection()
        
        if not ObjectId.is_valid(user_id):
            return None
        
        user_doc = await collection.find_one({"_id": ObjectId(user_id)})
        if user_doc:
            return User(**user_doc)
        return None
    
    async def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        collection = await self.get_collection()
        user_doc = await collection.find_one({"email": email.lower()})
        if user_doc:
            return User(**user_doc)
        return None
    
    async def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        collection = await self.get_collection()
        user_doc = await collection.find_one({"username": username.lower()})
        if user_doc:
            return User(**user_doc)
        return None
    
    async def get_user_by_username_or_email(self, identifier: str) -> Optional[User]:
        """Get user by username or email"""
        collection = await self.get_collection()
        user_doc = await collection.find_one({
            "$or": [
                {"email": identifier.lower()},
                {"username": identifier.lower()}
            ]
        })
        if user_doc:
            return User(**user_doc)
        return None
    
    async def update_user(self, user_id: str, user_data: UserUpdate) -> Optional[User]:
        """Update user information"""
        collection = await self.get_collection()
        
        if not ObjectId.is_valid(user_id):
            return None
        
        update_data = user_data.model_dump(exclude_unset=True)
        if update_data:
            update_data["fecha_modificacion"] = datetime.utcnow()
            
            result = await collection.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": update_data}
            )
            
            if result.modified_count > 0:
                return await self.get_user_by_id(user_id)
        
        return None
    
    async def update_last_login(self, user_id: str) -> bool:
        """Update user's last login timestamp"""
        collection = await self.get_collection()
        
        if not ObjectId.is_valid(user_id):
            return False
        
        result = await collection.update_one(
            {"_id": ObjectId(user_id)},
            {
                "$set": {
                    "last_login": datetime.utcnow(),
                    "failed_login_attempts": 0,
                    "account_locked_until": None
                }
            }
        )
        
        return result.modified_count > 0
    
    async def increment_failed_login_attempts(self, user_id: str) -> bool:
        """Increment failed login attempts counter"""
        collection = await self.get_collection()
        
        if not ObjectId.is_valid(user_id):
            return False
        
        # Lock account after 5 failed attempts for 30 minutes
        lock_until = datetime.utcnow() + timedelta(minutes=30)
        
        result = await collection.update_one(
            {"_id": ObjectId(user_id)},
            {
                "$inc": {"failed_login_attempts": 1},
                "$set": {
                    "account_locked_until": lock_until if await self._get_failed_attempts(user_id) >= 4 else None
                }
            }
        )
        
        return result.modified_count > 0
    
    async def _get_failed_attempts(self, user_id: str) -> int:
        """Get current failed login attempts count"""
        collection = await self.get_collection()
        user_doc = await collection.find_one(
            {"_id": ObjectId(user_id)},
            {"failed_login_attempts": 1}
        )
        return user_doc.get("failed_login_attempts", 0) if user_doc else 0
    
    async def update_password(self, user_id: str, new_password: str) -> bool:
        """Update user password"""
        collection = await self.get_collection()
        
        if not ObjectId.is_valid(user_id):
            return False
        
        hashed_password = auth_service.get_password_hash(new_password)
        
        result = await collection.update_one(
            {"_id": ObjectId(user_id)},
            {
                "$set": {
                    "hashed_password": hashed_password,
                    "password_reset_token": None,
                    "password_reset_expires": None,
                    "fecha_modificacion": datetime.utcnow()
                }
            }
        )
        
        return result.modified_count > 0
    
    async def set_password_reset_token(self, user_id: str, token: str, expires: datetime) -> bool:
        """Set password reset token"""
        collection = await self.get_collection()
        
        if not ObjectId.is_valid(user_id):
            return False
        
        result = await collection.update_one(
            {"_id": ObjectId(user_id)},
            {
                "$set": {
                    "password_reset_token": token,
                    "password_reset_expires": expires,
                    "fecha_modificacion": datetime.utcnow()
                }
            }
        )
        
        return result.modified_count > 0
    
    async def get_user_by_reset_token(self, token: str) -> Optional[User]:
        """Get user by password reset token"""
        collection = await self.get_collection()
        user_doc = await collection.find_one({
            "password_reset_token": token,
            "password_reset_expires": {"$gt": datetime.utcnow()}
        })
        if user_doc:
            return User(**user_doc)
        return None
    
    async def verify_email(self, user_id: str) -> bool:
        """Mark user email as verified"""
        collection = await self.get_collection()
        
        if not ObjectId.is_valid(user_id):
            return False
        
        result = await collection.update_one(
            {"_id": ObjectId(user_id)},
            {
                "$set": {
                    "is_email_verified": True,
                    "email_verification_token": None,
                    "fecha_modificacion": datetime.utcnow()
                }
            }
        )
        
        return result.modified_count > 0
    
    async def set_email_verification_token(self, user_id: str, token: str) -> bool:
        """Set email verification token"""
        collection = await self.get_collection()
        
        if not ObjectId.is_valid(user_id):
            return False
        
        result = await collection.update_one(
            {"_id": ObjectId(user_id)},
            {
                "$set": {
                    "email_verification_token": token,
                    "fecha_modificacion": datetime.utcnow()
                }
            }
        )
        
        return result.modified_count > 0
    
    async def get_user_by_verification_token(self, token: str) -> Optional[User]:
        """Get user by email verification token"""
        collection = await self.get_collection()
        user_doc = await collection.find_one({"email_verification_token": token})
        if user_doc:
            return User(**user_doc)
        return None
    
    async def update_user_status(self, user_id: str, status: UserStatus) -> bool:
        """Update user status"""
        collection = await self.get_collection()
        
        if not ObjectId.is_valid(user_id):
            return False
        
        result = await collection.update_one(
            {"_id": ObjectId(user_id)},
            {
                "$set": {
                    "status": status,
                    "fecha_modificacion": datetime.utcnow()
                }
            }
        )
        
        return result.modified_count > 0
    
    async def get_users_by_role(self, role: UserRole, skip: int = 0, limit: int = 100) -> List[User]:
        """Get users by role with pagination"""
        collection = await self.get_collection()
        cursor = collection.find({"role": role}).skip(skip).limit(limit)
        users = []
        async for user_doc in cursor:
            users.append(User(**user_doc))
        return users
    
    async def delete_user(self, user_id: str) -> bool:
        """Delete user (soft delete by setting status to inactive)"""
        collection = await self.get_collection()
        
        if not ObjectId.is_valid(user_id):
            return False
        
        result = await collection.update_one(
            {"_id": ObjectId(user_id)},
            {
                "$set": {
                    "status": UserStatus.INACTIVE,
                    "fecha_modificacion": datetime.utcnow()
                }
            }
        )
        
        return result.modified_count > 0


# Create repository instance
user_repository = UserRepository()