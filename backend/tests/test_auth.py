import pytest
from datetime import datetime, timedelta
from fastapi.testclient import TestClient
from app.core.auth import auth_service
from app.models.user import UserCreate
from app.models.enums import UserRole, UserStatus
from app.repositories.user_repository import user_repository


class TestAuthService:
    """Test authentication service functions"""
    
    def test_password_hashing(self):
        """Test password hashing and verification"""
        password = "TestPassword123!"
        hashed = auth_service.get_password_hash(password)
        
        assert hashed != password
        assert auth_service.verify_password(password, hashed)
        assert not auth_service.verify_password("wrong_password", hashed)
    
    def test_access_token_creation_and_verification(self):
        """Test access token creation and verification"""
        data = {"sub": "user123", "username": "testuser", "role": "teacher"}
        token = auth_service.create_access_token(data)
        
        assert token is not None
        assert isinstance(token, str)
        
        # Verify token
        payload = auth_service.verify_token(token, "access")
        assert payload["sub"] == "user123"
        assert payload["username"] == "testuser"
        assert payload["role"] == "teacher"
        assert payload["type"] == "access"
    
    def test_refresh_token_creation_and_verification(self):
        """Test refresh token creation and verification"""
        data = {"sub": "user123", "username": "testuser", "role": "teacher"}
        token = auth_service.create_refresh_token(data)
        
        assert token is not None
        assert isinstance(token, str)
        
        # Verify token
        payload = auth_service.verify_token(token, "refresh")
        assert payload["sub"] == "user123"
        assert payload["username"] == "testuser"
        assert payload["role"] == "teacher"
        assert payload["type"] == "refresh"
    
    def test_token_expiration(self):
        """Test token expiration"""
        data = {"sub": "user123", "username": "testuser", "role": "teacher"}
        
        # Create token with very short expiration
        short_expiry = timedelta(seconds=-1)  # Already expired
        token = auth_service.create_access_token(data, short_expiry)
        
        # Should raise exception for expired token
        with pytest.raises(Exception):
            auth_service.verify_token(token, "access")
    
    def test_invalid_token_type(self):
        """Test verification with wrong token type"""
        data = {"sub": "user123", "username": "testuser", "role": "teacher"}
        access_token = auth_service.create_access_token(data)
        
        # Should raise exception when verifying access token as refresh token
        with pytest.raises(Exception):
            auth_service.verify_token(access_token, "refresh")
    
    def test_generate_reset_token(self):
        """Test reset token generation"""
        token = auth_service.generate_reset_token()
        assert len(token) == 32
        assert token.isalnum()
    
    def test_generate_verification_token(self):
        """Test verification token generation"""
        token = auth_service.generate_verification_token()
        assert len(token) == 32
        assert token.isalnum()


@pytest.mark.asyncio
class TestUserRepository:
    """Test user repository functions"""
    
    async def test_create_user(self, clean_db):
        """Test user creation"""
        user_data = UserCreate(
            email="test@example.com",
            username="testuser",
            full_name="Test User",
            password="TestPassword123!",
            role=UserRole.TEACHER,
            institution="Test School"
        )
        
        user = await user_repository.create_user(user_data)
        
        assert user.email == "test@example.com"
        assert user.username == "testuser"
        assert user.full_name == "Test User"
        assert user.role == UserRole.TEACHER
        assert user.status == UserStatus.ACTIVE
        assert user.institution == "Test School"
        assert user.hashed_password != "TestPassword123!"
        assert not user.is_email_verified
        
        # Clean up
        await user_repository.delete_user(str(user.id))
    
    async def test_create_duplicate_user(self, clean_db):
        """Test creating user with duplicate email/username"""
        user_data = UserCreate(
            email="duplicate@example.com",
            username="duplicateuser",
            full_name="Duplicate User",
            password="TestPassword123!"
        )
        
        # Create first user
        user1 = await user_repository.create_user(user_data)
        
        # Try to create duplicate email
        with pytest.raises(ValueError, match="Email already registered"):
            await user_repository.create_user(user_data)
        
        # Try to create duplicate username
        user_data.email = "different@example.com"
        with pytest.raises(ValueError, match="Username already taken"):
            await user_repository.create_user(user_data)
        
        # Clean up
        await user_repository.delete_user(str(user1.id))
    
    async def test_get_user_by_id(self, clean_db):
        """Test getting user by ID"""
        user_data = UserCreate(
            email="getbyid@example.com",
            username="getbyiduser",
            full_name="Get By ID User",
            password="TestPassword123!"
        )
        
        created_user = await user_repository.create_user(user_data)
        retrieved_user = await user_repository.get_user_by_id(str(created_user.id))
        
        assert retrieved_user is not None
        assert retrieved_user.email == created_user.email
        assert retrieved_user.username == created_user.username
        
        # Test with invalid ID
        invalid_user = await user_repository.get_user_by_id("invalid_id")
        assert invalid_user is None
        
        # Clean up
        await user_repository.delete_user(str(created_user.id))
    
    async def test_get_user_by_email(self, clean_db):
        """Test getting user by email"""
        user_data = UserCreate(
            email="getbyemail@example.com",
            username="getbyemailuser",
            full_name="Get By Email User",
            password="TestPassword123!"
        )
        
        created_user = await user_repository.create_user(user_data)
        retrieved_user = await user_repository.get_user_by_email("getbyemail@example.com")
        
        assert retrieved_user is not None
        assert retrieved_user.id == created_user.id
        
        # Test case insensitive
        retrieved_user_upper = await user_repository.get_user_by_email("GETBYEMAIL@EXAMPLE.COM")
        assert retrieved_user_upper is not None
        assert retrieved_user_upper.id == created_user.id
        
        # Clean up
        await user_repository.delete_user(str(created_user.id))
    
    async def test_get_user_by_username_or_email(self, clean_db):
        """Test getting user by username or email"""
        user_data = UserCreate(
            email="getbyusernameoremail@example.com",
            username="getbyusernameoremail",
            full_name="Get By Username Or Email User",
            password="TestPassword123!"
        )
        
        created_user = await user_repository.create_user(user_data)
        
        # Test by email
        retrieved_by_email = await user_repository.get_user_by_username_or_email("getbyusernameoremail@example.com")
        assert retrieved_by_email is not None
        assert retrieved_by_email.id == created_user.id
        
        # Test by username
        retrieved_by_username = await user_repository.get_user_by_username_or_email("getbyusernameoremail")
        assert retrieved_by_username is not None
        assert retrieved_by_username.id == created_user.id
        
        # Clean up
        await user_repository.delete_user(str(created_user.id))
    
    async def test_update_last_login(self, clean_db):
        """Test updating last login timestamp"""
        user_data = UserCreate(
            email="lastlogin@example.com",
            username="lastloginuser",
            full_name="Last Login User",
            password="TestPassword123!"
        )
        
        created_user = await user_repository.create_user(user_data)
        original_last_login = created_user.last_login
        
        # Update last login
        success = await user_repository.update_last_login(str(created_user.id))
        assert success
        
        # Verify update
        updated_user = await user_repository.get_user_by_id(str(created_user.id))
        assert updated_user.last_login != original_last_login
        assert updated_user.failed_login_attempts == 0
        
        # Clean up
        await user_repository.delete_user(str(created_user.id))
    
    async def test_password_reset_flow(self, clean_db):
        """Test password reset token flow"""
        user_data = UserCreate(
            email="passwordreset@example.com",
            username="passwordresetuser",
            full_name="Password Reset User",
            password="TestPassword123!"
        )
        
        created_user = await user_repository.create_user(user_data)
        
        # Set reset token
        token = "reset_token_123"
        expires = datetime.utcnow() + timedelta(hours=1)
        success = await user_repository.set_password_reset_token(str(created_user.id), token, expires)
        assert success
        
        # Get user by reset token
        user_by_token = await user_repository.get_user_by_reset_token(token)
        assert user_by_token is not None
        assert user_by_token.id == created_user.id
        
        # Update password
        new_password = "NewPassword123!"
        success = await user_repository.update_password(str(created_user.id), new_password)
        assert success
        
        # Verify password was updated
        updated_user = await user_repository.get_user_by_id(str(created_user.id))
        assert auth_service.verify_password(new_password, updated_user.hashed_password)
        assert updated_user.password_reset_token is None
        
        # Clean up
        await user_repository.delete_user(str(created_user.id))


@pytest.mark.asyncio
class TestAuthEndpoints:
    """Test authentication API endpoints"""
    
    async def test_register_endpoint(self, client: TestClient, clean_db):
        """Test user registration endpoint"""
        user_data = {
            "email": "register@example.com",
            "username": "registeruser",
            "full_name": "Register User",
            "password": "TestPassword123!",
            "role": "teacher",
            "institution": "Test School"
        }
        
        response = client.post("/api/v1/auth/register", json=user_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "register@example.com"
        assert data["username"] == "registeruser"
        assert data["full_name"] == "Register User"
        assert data["role"] == "teacher"
        assert data["institution"] == "Test School"
        assert "hashed_password" not in data
        
        # Clean up
        user = await user_repository.get_user_by_email("register@example.com")
        if user:
            await user_repository.delete_user(str(user.id))
    
    async def test_register_invalid_password(self, client: TestClient, clean_db):
        """Test registration with invalid password"""
        user_data = {
            "email": "invalid@example.com",
            "username": "invaliduser",
            "full_name": "Invalid User",
            "password": "weak",  # Too weak
            "role": "teacher"
        }
        
        response = client.post("/api/v1/auth/register", json=user_data)
        assert response.status_code == 422  # Validation error
    
    async def test_login_endpoint(self, client: TestClient, clean_db):
        """Test user login endpoint"""
        # Create user first
        user_data = UserCreate(
            email="login@example.com",
            username="loginuser",
            full_name="Login User",
            password="TestPassword123!"
        )
        created_user = await user_repository.create_user(user_data)
        
        # Test login with username
        login_data = {
            "username_or_email": "loginuser",
            "password": "TestPassword123!"
        }
        
        response = client.post("/api/v1/auth/login", json=login_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
        
        # Test login with email
        login_data["username_or_email"] = "login@example.com"
        response = client.post("/api/v1/auth/login", json=login_data)
        assert response.status_code == 200
        
        # Clean up
        await user_repository.delete_user(str(created_user.id))
    
    async def test_login_invalid_credentials(self, client: TestClient, clean_db):
        """Test login with invalid credentials"""
        login_data = {
            "username_or_email": "nonexistent",
            "password": "wrongpassword"
        }
        
        response = client.post("/api/v1/auth/login", json=login_data)
        assert response.status_code == 401
        assert "Invalid credentials" in response.json()["detail"]
    
    async def test_get_current_user_endpoint(self, client: TestClient, clean_db):
        """Test getting current user information"""
        # Create user and login
        user_data = UserCreate(
            email="currentuser@example.com",
            username="currentuser",
            full_name="Current User",
            password="TestPassword123!"
        )
        created_user = await user_repository.create_user(user_data)
        
        # Login to get token
        login_data = {
            "username_or_email": "currentuser",
            "password": "TestPassword123!"
        }
        login_response = client.post("/api/v1/auth/login", json=login_data)
        token = login_response.json()["access_token"]
        
        # Get current user info
        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/api/v1/auth/me", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "currentuser@example.com"
        assert data["username"] == "currentuser"
        assert data["full_name"] == "Current User"
        
        # Clean up
        await user_repository.delete_user(str(created_user.id))
    
    async def test_get_current_user_unauthorized(self, client: TestClient, clean_db):
        """Test getting current user without token"""
        response = client.get("/api/v1/auth/me")
        assert response.status_code == 403  # No authorization header
    
    async def test_change_password_endpoint(self, client: TestClient, clean_db):
        """Test password change endpoint"""
        # Create user and login
        user_data = UserCreate(
            email="changepass@example.com",
            username="changepassuser",
            full_name="Change Pass User",
            password="OldPassword123!"
        )
        created_user = await user_repository.create_user(user_data)
        
        # Login to get token
        login_data = {
            "username_or_email": "changepassuser",
            "password": "OldPassword123!"
        }
        login_response = client.post("/api/v1/auth/login", json=login_data)
        token = login_response.json()["access_token"]
        
        # Change password
        change_data = {
            "current_password": "OldPassword123!",
            "new_password": "NewPassword123!"
        }
        headers = {"Authorization": f"Bearer {token}"}
        response = client.post("/api/v1/auth/change-password", json=change_data, headers=headers)
        
        assert response.status_code == 200
        assert "Password updated successfully" in response.json()["message"]
        
        # Verify old password no longer works
        login_data["password"] = "OldPassword123!"
        response = client.post("/api/v1/auth/login", json=login_data)
        assert response.status_code == 401
        
        # Verify new password works
        login_data["password"] = "NewPassword123!"
        response = client.post("/api/v1/auth/login", json=login_data)
        assert response.status_code == 200
        
        # Clean up
        await user_repository.delete_user(str(created_user.id))
    
    async def test_refresh_token_endpoint(self, client: TestClient, clean_db):
        """Test token refresh endpoint"""
        # Create user and login
        user_data = UserCreate(
            email="refresh@example.com",
            username="refreshuser",
            full_name="Refresh User",
            password="TestPassword123!"
        )
        created_user = await user_repository.create_user(user_data)
        
        # Login to get tokens
        login_data = {
            "username_or_email": "refreshuser",
            "password": "TestPassword123!"
        }
        login_response = client.post("/api/v1/auth/login", json=login_data)
        refresh_token = login_response.json()["refresh_token"]
        
        # Refresh tokens
        response = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
        
        # Clean up
        await user_repository.delete_user(str(created_user.id))