from typing import Optional
from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.core.auth import auth_service
from app.core.exceptions import AppException, UnauthorizedError, ForbiddenError
from app.models.user import User
from app.models.enums import UserRole
from app.repositories.user_repository import user_repository


# Security scheme
security = HTTPBearer()


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> User:
    """Get current authenticated user"""
    try:
        # Verify token
        payload = auth_service.verify_token(credentials.credentials, "access")
        user_id = payload.get("sub")
        
        if user_id is None:
            raise UnauthorizedError("Could not validate credentials")
        
        # Get user from database
        user = await user_repository.get_user_by_id(user_id)
        if user is None:
            raise UnauthorizedError("User not found")
        
        # Check if user is active
        if not user.is_active():
            raise UnauthorizedError("User account is inactive")
        
        # Check if user is locked
        if user.is_locked():
            raise UnauthorizedError("User account is locked")
        
        return user
        
    except UnauthorizedError:
        raise
    except AppException:
        # Dejar pasar cualquier otra excepción de aplicación ya tipada
        raise
    except Exception as e:
        # Cualquier fallo inesperado al validar las credenciales se
        # traduce a 401 sin exponer detalles internos
        raise UnauthorizedError("Could not validate credentials")


async def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """Get current active user (alias for get_current_user)"""
    return current_user


def require_role(required_role: UserRole):
    """Dependency factory for role-based access control"""
    async def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if not current_user.has_role(required_role):
            raise ForbiddenError("Insufficient permissions")
        return current_user
    return role_checker


def require_admin():
    """Dependency for admin-only access"""
    return require_role(UserRole.ADMIN)


def require_teacher():
    """Dependency for teacher access"""
    return require_role(UserRole.TEACHER)


async def get_current_admin(current_user: User = Depends(require_admin())) -> User:
    """Get current admin user"""
    return current_user


async def get_current_teacher(current_user: User = Depends(require_teacher())) -> User:
    """Get current teacher user"""
    return current_user


async def get_optional_user(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)) -> Optional[User]:
    """Get current user if authenticated, otherwise None"""
    if credentials is None:
        return None
    
    try:
        return await get_current_user(credentials)
    except AppException:
        return None
