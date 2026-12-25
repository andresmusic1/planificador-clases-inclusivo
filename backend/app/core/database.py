from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class Database:
    client: AsyncIOMotorClient = None
    database: AsyncIOMotorDatabase = None


db = Database()


async def connect_to_mongo():
    """Create database connection"""
    logger.info("Connecting to MongoDB...")
    db.client = AsyncIOMotorClient(settings.MONGODB_URL)
    db.database = db.client[settings.DATABASE_NAME]
    
    # Test connection
    try:
        await db.client.admin.command('ping')
        logger.info("Successfully connected to MongoDB")
    except Exception as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
        raise


async def close_mongo_connection():
    """Close database connection"""
    logger.info("Closing MongoDB connection...")
    if db.client:
        db.client.close()


async def get_database() -> AsyncIOMotorDatabase:
    """Get database instance"""
    return db.database


async def create_indexes():
    """Create database indexes for optimal query performance"""
    database = await get_database()
    
    # Planificaciones collection indexes
    planificaciones = database.planificaciones
    await planificaciones.create_index("docente_id")
    await planificaciones.create_index("area_conocimiento")
    await planificaciones.create_index("grado")
    await planificaciones.create_index("fecha_creacion")
    await planificaciones.create_index("estado")
    await planificaciones.create_index([("titulo", "text"), ("objetivo_general", "text")])
    
    # Plantillas collection indexes
    plantillas = database.plantillas
    await plantillas.create_index("area_conocimiento")
    await plantillas.create_index("grado")
    await plantillas.create_index("popularidad")
    await plantillas.create_index("etiquetas")
    await plantillas.create_index([("nombre", "text"), ("descripcion", "text")])
    
    # Users collection indexes
    users = database.users
    await users.create_index("email", unique=True)
    await users.create_index("username", unique=True)
    
    logger.info("Database indexes created successfully")