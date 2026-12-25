import pytest
from app.core.auth import auth_service
from app.models.user import UserCreate
from app.models.enums import UserRole, UserStatus


class TestAuthenticationIntegration:
    """Integration tests for authentication system components"""
    
    def test_complete_password_flow(self):
        """Test complete password hashing and verification flow"""
        password = "TestPassword123!"
        
        # Hash password
        hashed = auth_service.get_password_hash(password)
        assert hashed != password
        assert len(hashed) > 50  # bcrypt hashes are long
        
        # Verify correct password
        assert auth_service.verify_password(password, hashed)
        
        # Verify incorrect password
        assert not auth_service.verify_password("WrongPassword123!", hashed)
        assert not auth_service.verify_password("", hashed)
    
    def test_complete_token_flow(self):
        """Test complete JWT token creation and verification flow"""
        user_data = {
            "sub": "507f1f77bcf86cd799439011",
            "username": "testuser",
            "role": UserRole.TEACHER
        }
        
        # Create access token
        access_token = auth_service.create_access_token(user_data)
        assert access_token is not None
        assert isinstance(access_token, str)
        assert len(access_token) > 100  # JWT tokens are long
        
        # Verify access token
        payload = auth_service.verify_token(access_token, "access")
        assert payload["sub"] == user_data["sub"]
        assert payload["username"] == user_data["username"]
        assert payload["role"] == user_data["role"]
        assert payload["type"] == "access"
        
        # Create refresh token
        refresh_token = auth_service.create_refresh_token(user_data)
        assert refresh_token is not None
        assert isinstance(refresh_token, str)
        assert refresh_token != access_token
        
        # Verify refresh token
        refresh_payload = auth_service.verify_token(refresh_token, "refresh")
        assert refresh_payload["sub"] == user_data["sub"]
        assert refresh_payload["username"] == user_data["username"]
        assert refresh_payload["role"] == user_data["role"]
        assert refresh_payload["type"] == "refresh"
    
    def test_user_model_validation(self):
        """Test user model validation and methods"""
        # Test valid user creation
        user_data = UserCreate(
            email="test@example.com",
            username="testuser",
            full_name="Test User",
            password="TestPassword123!",
            role=UserRole.TEACHER,
            institution="Test School",
            subject_areas=["Mathematics", "Science"],
            grade_levels=["6", "7", "8"]
        )
        
        assert user_data.email == "test@example.com"
        assert user_data.username == "testuser"
        assert user_data.full_name == "Test User"
        assert user_data.password == "TestPassword123!"
        assert user_data.role == UserRole.TEACHER
        assert user_data.institution == "Test School"
        assert user_data.subject_areas == ["Mathematics", "Science"]
        assert user_data.grade_levels == ["6", "7", "8"]
    
    def test_user_role_and_status_logic(self):
        """Test user role and status checking logic"""
        from app.models.user import User
        from datetime import datetime, timedelta
        
        # Create teacher user
        teacher = User(
            email="teacher@example.com",
            username="teacher",
            full_name="Teacher User",
            hashed_password="hashed_password",
            role=UserRole.TEACHER,
            status=UserStatus.ACTIVE
        )
        
        # Test role methods
        assert teacher.is_teacher()
        assert not teacher.is_admin()
        assert teacher.has_role(UserRole.TEACHER)
        assert not teacher.has_role(UserRole.ADMIN)
        
        # Test status methods
        assert teacher.is_active()
        assert not teacher.is_locked()
        
        # Create admin user
        admin = User(
            email="admin@example.com",
            username="admin",
            full_name="Admin User",
            hashed_password="hashed_password",
            role=UserRole.ADMIN,
            status=UserStatus.ACTIVE
        )
        
        # Test admin role methods
        assert not admin.is_teacher()
        assert admin.is_admin()
        assert admin.has_role(UserRole.ADMIN)
        assert not admin.has_role(UserRole.TEACHER)
        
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
        assert not inactive_user.is_locked()
    
    def test_token_security_features(self):
        """Test token security features"""
        user_data = {
            "sub": "507f1f77bcf86cd799439011",
            "username": "testuser",
            "role": UserRole.TEACHER
        }
        
        # JWTs con el mismo payload creados dentro del mismo segundo son
        # byte-idénticos (los timestamps tienen granularidad de 1s y el
        # token no incluye jti/nonce), así que se verifica que los tokens
        # difieran cuando difiere el payload.
        token1 = auth_service.create_access_token(user_data)
        token2 = auth_service.create_access_token(
            {**user_data, "sub": "507f1f77bcf86cd799439012"}
        )
        assert token1 != token2
        
        # Test that access and refresh tokens are different
        access_token = auth_service.create_access_token(user_data)
        refresh_token = auth_service.create_refresh_token(user_data)
        assert access_token != refresh_token
        
        # Test token type validation
        with pytest.raises(Exception):  # Should raise HTTPException
            auth_service.verify_token(access_token, "refresh")
        
        with pytest.raises(Exception):  # Should raise HTTPException
            auth_service.verify_token(refresh_token, "access")
    
    def test_password_security_requirements(self):
        """Test password security requirements"""
        # Test password hashing produces different results
        password = "TestPassword123!"
        hash1 = auth_service.get_password_hash(password)
        hash2 = auth_service.get_password_hash(password)
        assert hash1 != hash2  # bcrypt should produce different salts
        
        # But both should verify correctly
        assert auth_service.verify_password(password, hash1)
        assert auth_service.verify_password(password, hash2)
        
        # Test that similar passwords produce different hashes
        password1 = "TestPassword123!"
        password2 = "TestPassword124!"
        hash1 = auth_service.get_password_hash(password1)
        hash2 = auth_service.get_password_hash(password2)
        assert hash1 != hash2
        
        # Cross-verification should fail
        assert not auth_service.verify_password(password1, hash2)
        assert not auth_service.verify_password(password2, hash1)
    
    def test_token_generation_utilities(self):
        """Test token generation utilities"""
        # Test reset token generation
        reset_token1 = auth_service.generate_reset_token()
        reset_token2 = auth_service.generate_reset_token()
        
        assert len(reset_token1) == 32
        assert len(reset_token2) == 32
        assert reset_token1 != reset_token2
        assert reset_token1.isalnum()
        assert reset_token2.isalnum()
        
        # Test verification token generation
        verify_token1 = auth_service.generate_verification_token()
        verify_token2 = auth_service.generate_verification_token()
        
        assert len(verify_token1) == 32
        assert len(verify_token2) == 32
        assert verify_token1 != verify_token2
        assert verify_token1.isalnum()
        assert verify_token2.isalnum()
    
    def test_authentication_data_structures(self):
        """Test authentication-related data structures"""
        from app.core.auth import Token, TokenData
        
        # Test Token model
        token = Token(
            access_token="access_token_value",
            refresh_token="refresh_token_value"
        )
        
        assert token.access_token == "access_token_value"
        assert token.refresh_token == "refresh_token_value"
        assert token.token_type == "bearer"  # Default value
        
        # Test TokenData
        token_data = TokenData(
            user_id="507f1f77bcf86cd799439011",
            username="testuser",
            role="teacher"
        )
        
        assert token_data.user_id == "507f1f77bcf86cd799439011"
        assert token_data.username == "testuser"
        assert token_data.role == "teacher"


class TestAuthenticationErrorHandling:
    """Test error handling in authentication system"""
    
    def test_invalid_token_handling(self):
        """Test handling of invalid tokens"""
        # Test completely invalid token
        with pytest.raises(Exception):
            auth_service.verify_token("invalid_token", "access")
        
        # Test empty token
        with pytest.raises(Exception):
            auth_service.verify_token("", "access")
        
        # Test malformed JWT
        with pytest.raises(Exception):
            auth_service.verify_token("header.payload", "access")
    
    def test_password_edge_cases(self):
        """Test password handling edge cases"""
        # Empty password: bcrypt/passlib no lanza excepción; hashea y
        # verifica de forma coherente (la app exige mínimo 8 caracteres a
        # nivel de esquema UserCreate, no a nivel criptográfico).
        empty_hash = auth_service.get_password_hash("")
        assert auth_service.verify_password("", empty_hash)
        assert not auth_service.verify_password("notempty", empty_hash)

        # Very long password: bcrypt trunca a 72 bytes; el hash y la
        # verificación siguen siendo coherentes.
        long_password = "a" * 1000
        hashed = auth_service.get_password_hash(long_password)
        assert auth_service.verify_password(long_password, hashed)
        
        # Test password with special characters
        special_password = "Test!@#$%^&*()_+-=[]{}|;:,.<>?Password123"
        hashed = auth_service.get_password_hash(special_password)
        assert auth_service.verify_password(special_password, hashed)
    
    def test_user_validation_edge_cases(self):
        """Test user model validation edge cases"""
        from app.models.user import UserCreate
        from pydantic import ValidationError
        
        # Test minimum valid user
        min_user = UserCreate(
            email="a@b.co",
            username="abc",
            full_name="AB",
            password="Password123!"
        )
        assert min_user.email == "a@b.co"
        assert min_user.username == "abc"
        assert min_user.full_name == "AB"
        
        # Test email validation
        with pytest.raises(ValidationError):
            UserCreate(
                email="invalid-email",
                username="testuser",
                full_name="Test User",
                password="Password123!"
            )
        
        # Test username too short
        with pytest.raises(ValidationError):
            UserCreate(
                email="test@example.com",
                username="ab",  # Too short
                full_name="Test User",
                password="Password123!"
            )
        
        # Test full name too short
        with pytest.raises(ValidationError):
            UserCreate(
                email="test@example.com",
                username="testuser",
                full_name="A",  # Too short
                password="Password123!"
            )