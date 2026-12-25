import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch


class TestApp:
    """Tests for FastAPI application setup"""
    
    @patch('app.core.database.connect_to_mongo', new_callable=AsyncMock)
    @patch('app.core.database.create_indexes', new_callable=AsyncMock)
    @patch('app.core.database.close_mongo_connection', new_callable=AsyncMock)
    def test_app_creation(self, mock_close, mock_indexes, mock_connect):
        """Test that the FastAPI app can be created and basic endpoints work"""
        from main import app
        
        client = TestClient(app)
        
        # Test root endpoint
        response = client.get("/")
        assert response.status_code == 200
        assert response.json() == {"message": "Inclusive Class Planner API"}
        
        # Test health endpoint
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}
        
        # Test API v1 health endpoint
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        assert response.json() == {"status": "API v1 healthy"}
    
    def test_app_configuration(self):
        """Test app configuration"""
        from main import app
        from app.core.config import settings
        
        assert app.title == settings.PROJECT_NAME
        assert app.version == settings.VERSION
        assert app.description == "Inclusive Class Planner API"
    
    def test_cors_middleware(self):
        """Test CORS middleware is configured"""
        from main import app
        
        # Check that CORS middleware is added (FastAPI wraps it in Middleware class)
        middleware_classes = [middleware.cls.__name__ for middleware in app.user_middleware]
        assert "CORSMiddleware" in middleware_classes
    
    def test_api_router_inclusion(self):
        """Test that API router is included"""
        from main import app
        from app.core.config import settings
        
        # Check that routes are registered
        routes = [route.path for route in app.routes]
        assert "/" in routes
        assert "/health" in routes
        assert f"{settings.API_V1_STR}/health" in routes