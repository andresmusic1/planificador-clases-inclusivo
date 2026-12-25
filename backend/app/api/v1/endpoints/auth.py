from datetime import datetime, timedelta
from typing import Any
from fastapi import APIRouter, Depends, status
from fastapi.security import HTTPBearer
from pydantic import BaseModel
from app.models.user import (
    User, UserCreate, UserLogin, UserResponse, ChangePassword,
    PasswordReset, PasswordResetConfirm
)
from app.core.auth import auth_service, Token
from app.core.dependencies import get_current_user, get_current_active_user
from app.core.exceptions import AppException, AppValidationError, UnauthorizedError
from app.repositories.user_repository import user_repository


router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate) -> Any:
    """Register a new user"""
    try:
        # Create user
        user = await user_repository.create_user(user_data)
        
        # Generate email verification token
        verification_token = auth_service.generate_verification_token()
        await user_repository.set_email_verification_token(str(user.id), verification_token)
        
        # TODO: Send verification email (implement email service)
        
        return UserResponse(
            id=str(user.id),
            email=user.email,
            username=user.username,
            full_name=user.full_name,
            role=user.role,
            status=user.status,
            institution=user.institution,
            subject_areas=user.subject_areas,
            grade_levels=user.grade_levels,
            last_login=user.last_login,
            is_email_verified=user.is_email_verified,
            fecha_creacion=user.fecha_creacion,
            fecha_modificacion=user.fecha_modificacion
        )
        
    except ValueError as e:
        # Error de reglas de negocio (p. ej. email/username duplicado)
        raise AppValidationError(str(e))


@router.post("/login", response_model=Token)
async def login(user_credentials: UserLogin) -> Any:
    """Authenticate user and return JWT tokens"""
    # Get user by username or email
    user = await user_repository.get_user_by_username_or_email(
        user_credentials.username_or_email
    )
    
    if not user:
        raise UnauthorizedError("Invalid credentials")
    
    # Check if account is locked
    if user.is_locked():
        raise UnauthorizedError("Account is locked due to too many failed login attempts")
    
    # Check if account is active
    if not user.is_active():
        raise UnauthorizedError("Account is inactive")
    
    # Verify password
    if not auth_service.verify_password(user_credentials.password, user.hashed_password):
        # Increment failed login attempts
        await user_repository.increment_failed_login_attempts(str(user.id))
        raise UnauthorizedError("Invalid credentials")
    
    # Update last login
    await user_repository.update_last_login(str(user.id))
    
    # Create tokens
    token_data = {
        "sub": str(user.id),
        "username": user.username,
        "role": user.role
    }
    
    access_token = auth_service.create_access_token(token_data)
    refresh_token = auth_service.create_refresh_token(token_data)
    
    return Token(
        access_token=access_token,
        refresh_token=refresh_token
    )


class RefreshTokenRequest(BaseModel):
    refresh_token: str

@router.post("/refresh", response_model=Token)
async def refresh_token(request: RefreshTokenRequest) -> Any:
    """Refresh access token using refresh token"""
    # Verify refresh token (UnauthorizedError si es inválido o está expirado)
    payload = auth_service.verify_token(request.refresh_token, "refresh")
    user_id = payload.get("sub")
    
    if user_id is None:
        raise UnauthorizedError("Invalid refresh token")
    
    # Get user to ensure they still exist and are active
    user = await user_repository.get_user_by_id(user_id)
    if not user or not user.is_active():
        raise UnauthorizedError("User not found or inactive")
    
    # Create new tokens
    token_data = {
        "sub": str(user.id),
        "username": user.username,
        "role": user.role
    }
    
    new_access_token = auth_service.create_access_token(token_data)
    new_refresh_token = auth_service.create_refresh_token(token_data)
    
    return Token(
        access_token=new_access_token,
        refresh_token=new_refresh_token
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_active_user)) -> Any:
    """Get current user information"""
    return UserResponse(
        id=str(current_user.id),
        email=current_user.email,
        username=current_user.username,
        full_name=current_user.full_name,
        role=current_user.role,
        status=current_user.status,
        institution=current_user.institution,
        subject_areas=current_user.subject_areas,
        grade_levels=current_user.grade_levels,
        last_login=current_user.last_login,
        is_email_verified=current_user.is_email_verified,
        fecha_creacion=current_user.fecha_creacion,
        fecha_modificacion=current_user.fecha_modificacion
    )


@router.post("/change-password", status_code=status.HTTP_200_OK)
async def change_password(
    password_data: ChangePassword,
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Change user password"""
    # Verify current password
    if not auth_service.verify_password(password_data.current_password, current_user.hashed_password):
        raise AppValidationError("Current password is incorrect")
    
    # Update password
    success = await user_repository.update_password(str(current_user.id), password_data.new_password)
    
    if not success:
        raise AppException("Failed to update password")
    
    return {"message": "Password updated successfully"}


@router.post("/forgot-password", status_code=status.HTTP_200_OK)
async def forgot_password(password_reset: PasswordReset) -> Any:
    """Request password reset"""
    user = await user_repository.get_user_by_email(password_reset.email)
    
    # Always return success to prevent email enumeration
    if user:
        # Generate reset token
        reset_token = auth_service.generate_reset_token()
        expires = datetime.utcnow() + timedelta(hours=1)  # Token expires in 1 hour
        
        await user_repository.set_password_reset_token(str(user.id), reset_token, expires)
        
        # TODO: Send password reset email (implement email service)
    
    return {"message": "If the email exists, a password reset link has been sent"}


@router.post("/reset-password", status_code=status.HTTP_200_OK)
async def reset_password(reset_data: PasswordResetConfirm) -> Any:
    """Reset password using reset token"""
    user = await user_repository.get_user_by_reset_token(reset_data.token)
    
    if not user:
        raise AppValidationError("Invalid or expired reset token")
    
    # Update password
    success = await user_repository.update_password(str(user.id), reset_data.new_password)
    
    if not success:
        raise AppException("Failed to reset password")
    
    return {"message": "Password reset successfully"}


@router.post("/verify-email/{token}", status_code=status.HTTP_200_OK)
async def verify_email(token: str) -> Any:
    """Verify user email using verification token"""
    user = await user_repository.get_user_by_verification_token(token)
    
    if not user:
        raise AppValidationError("Invalid verification token")
    
    # Mark email as verified
    success = await user_repository.verify_email(str(user.id))
    
    if not success:
        raise AppException("Failed to verify email")
    
    return {"message": "Email verified successfully"}


@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(current_user: User = Depends(get_current_active_user)) -> Any:
    """Logout user (client should discard tokens)"""
    # In a more sophisticated implementation, you might want to:
    # 1. Add tokens to a blacklist
    # 2. Store active sessions in database
    # 3. Implement token revocation
    
    return {"message": "Logged out successfully"}