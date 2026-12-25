import pytest
from app.core.database import Database, db
from app.core.config import settings


class TestDatabaseSetup:
    """Tests for database setup and configuration"""
    
    def test_database_instance_creation(self):
        """Test that Database class can be instantiated"""
        database = Database()
        assert database.client is None
        assert database.database is None
    
    def test_database_singleton(self):
        """Test that db is a singleton instance"""
        assert isinstance(db, Database)
        assert db.client is None
        assert db.database is None
    
    def test_database_configuration(self):
        """Test database configuration from settings"""
        assert settings.MONGODB_URL == "mongodb://localhost:27017"
        assert settings.DATABASE_NAME == "planificador_clases"
    
    def test_database_imports(self):
        """Test that all database functions can be imported"""
        from app.core.database import (
            connect_to_mongo,
            close_mongo_connection,
            get_database,
            create_indexes
        )
        
        # Test that functions are callable
        assert callable(connect_to_mongo)
        assert callable(close_mongo_connection)
        assert callable(get_database)
        assert callable(create_indexes)