import pytest
from fastapi.testclient import TestClient
from app.core.auth import auth_service
from app.models.enums import UserRole


class TestAuthMiddleware:
    """Test authentication middleware and dependencies"""
    
    def test_protected_endpoint_without_token(self, client: TestClient):
        """Test accessing protected endpoint without token"""
        response = client.get("/api/v1/auth/me")
        assert response.status_code == 403  # No authorization header
    
    def test_protected_endpoint_with_invalid_token(self, client: TestClient):
        """Test accessing protected endpoint with invalid token"""
        headers = {"Authorization": "Bearer invalid_token"}
        response = client.get("/api/v1/auth/me", headers=headers)
        assert response.status_code == 401
    
    def test_protected_endpoint_with_valid_token(self, client_with_db: TestClient):
        """Test accessing protected endpoint with valid token

        Usa `client_with_db` porque la dependencia `get_current_user` busca
        el usuario en la base de datos; con una BD mongomock fresca (vacía)
        el lookup devuelve None → 401 "User not found".
        """
        # Create a valid token
        token_data = {
            "sub": "507f1f77bcf86cd799439011",  # Valid ObjectId format
            "username": "testuser",
            "role": UserRole.TEACHER
        }
        token = auth_service.create_access_token(token_data)
        
        headers = {"Authorization": f"Bearer {token}"}
        response = client_with_db.get("/api/v1/auth/me", headers=headers)
        
        # This will fail because user doesn't exist in database, but token validation should pass
        # We expect 401 because user lookup fails, not 403 (no token) or 422 (invalid token format)
        assert response.status_code == 401
        assert "User not found" in response.json()["detail"]
    
    def test_token_expiration_handling(self, client: TestClient):
        """Test handling of expired tokens"""
        from datetime import timedelta
        
        # Create an expired token
        token_data = {
            "sub": "507f1f77bcf86cd799439011",
            "username": "testuser", 
            "role": UserRole.TEACHER
        }
        expired_token = auth_service.create_access_token(
            token_data, 
            expires_delta=timedelta(seconds=-1)  # Already expired
        )
        
        headers = {"Authorization": f"Bearer {expired_token}"}
        response = client.get("/api/v1/auth/me", headers=headers)
        
        assert response.status_code == 401
        assert "expired" in response.json()["detail"].lower()
    
    def test_refresh_token_as_access_token(self, client: TestClient):
        """Test using refresh token as access token (should fail)"""
        token_data = {
            "sub": "507f1f77bcf86cd799439011",
            "username": "testuser",
            "role": UserRole.TEACHER
        }
        refresh_token = auth_service.create_refresh_token(token_data)
        
        headers = {"Authorization": f"Bearer {refresh_token}"}
        response = client.get("/api/v1/auth/me", headers=headers)
        
        assert response.status_code == 401
        assert "Invalid token type" in response.json()["detail"]


class TestPasswordValidation:
    """Test password validation logic"""
    
    def test_password_strength_validation(self):
        """Test password strength requirements"""
        from app.models.user import UserCreate
        from pydantic import ValidationError
        
        # Test weak passwords
        weak_passwords = [
            "123456",  # Too short, no letters
            "password",  # No uppercase, no digits
            "PASSWORD",  # No lowercase, no digits
            "Password",  # No digits
            "Password123",  # Valid (should not raise error)
        ]
        
        for password in weak_passwords[:-1]:  # Exclude the last valid one
            with pytest.raises(ValidationError):
                UserCreate(
                    email="test@example.com",
                    username="testuser",
                    full_name="Test User",
                    password=password
                )
        
        # Test valid password (should not raise error)
        valid_user = UserCreate(
            email="test@example.com",
            username="testuser",
            full_name="Test User",
            password="Password123!"
        )
        assert valid_user.password == "Password123!"
    
    def test_username_validation(self):
        """Test username validation rules.

        Las reglas (solo letras, dígitos, guiones y guiones bajos;
        normalización a minúsculas) viven en el modelo `User`, no en
        `UserCreate` (que solo valida longitud); `create_user` del
        repositorio además aplica `.lower()` al construir el documento.
        """
        from app.models.user import User
        from pydantic import ValidationError

        def make_user(username: str) -> User:
            return User(
                email="test@example.com",
                username=username,
                full_name="Test User",
                hashed_password="hashed_password"
            )

        # Test invalid usernames
        invalid_usernames = [
            "ab",  # Too short
            "user@name",  # Invalid characters
            "user name",  # Spaces not allowed
            "user.name",  # Dots not allowed
        ]

        for username in invalid_usernames:
            with pytest.raises(ValidationError):
                make_user(username)

        # Test valid usernames (normalizados a minúsculas por el validator)
        valid_usernames = ["user_name", "user-name", "username123", "user123"]

        for username in valid_usernames:
            user = make_user(username)
            assert user.username == username.lower()

        # El uso de mayúsculas también se normaliza
        assert make_user("UserName123").username == "username123"


class TestRoleBasedAccess:
    """Test role-based access control logic"""
    
    def test_user_role_methods(self):
        """Test user role checking methods"""
        from app.models.user import User
        from app.models.enums import UserRole, UserStatus
        
        # Create teacher user
        teacher_user = User(
            email="teacher@example.com",
            username="teacher",
            full_name="Teacher User",
            hashed_password="hashed_password",
            role=UserRole.TEACHER,
            status=UserStatus.ACTIVE
        )
        
        assert teacher_user.is_teacher()
        assert not teacher_user.is_admin()
        assert teacher_user.has_role(UserRole.TEACHER)
        assert not teacher_user.has_role(UserRole.ADMIN)
        assert teacher_user.is_active()
        
        # Create admin user
        admin_user = User(
            email="admin@example.com",
            username="admin",
            full_name="Admin User",
            hashed_password="hashed_password",
            role=UserRole.ADMIN,
            status=UserStatus.ACTIVE
        )
        
        assert not admin_user.is_teacher()
        assert admin_user.is_admin()
        assert admin_user.has_role(UserRole.ADMIN)
        assert not admin_user.has_role(UserRole.TEACHER)
        assert admin_user.is_active()
    
    def test_user_status_methods(self):
        """Test user status checking methods"""
        from app.models.user import User
        from app.models.enums import UserRole, UserStatus
        from datetime import datetime, timedelta
        
        # Test active user
        active_user = User(
            email="active@example.com",
            username="active",
            full_name="Active User",
            hashed_password="hashed_password",
            role=UserRole.TEACHER,
            status=UserStatus.ACTIVE
        )
        
        assert active_user.is_active()
        assert not active_user.is_locked()
        
        # Test inactive user
        inactive_user = User(
            email="inactive@example.com",
            username="inactive",
            full_name="Inactive User",
            hashed_password="hashed_password",
            role=UserRole.TEACHER,
            status=UserStatus.INACTIVE
        )
        
        assert not inactive_user.is_active()
        
        # Test locked user
        locked_user = User(
            email="locked@example.com",
            username="locked",
            full_name="Locked User",
            hashed_password="hashed_password",
            role=UserRole.TEACHER,
            status=UserStatus.ACTIVE,
            account_locked_until=datetime.utcnow() + timedelta(hours=1)
        )
        
        assert locked_user.is_active()  # Status is active
        assert locked_user.is_locked()  # But account is locked