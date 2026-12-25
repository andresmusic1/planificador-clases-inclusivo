import pytest
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.core.database import create_indexes, get_database
from app.models.lesson_plan import Planificacion
from app.models.student import PerfilEstudiante
from app.models.enums import TipoEstudiante, EstadoPlanificacion


class TestDatabaseOperations:
    """Tests for database operations and indexes"""
    
    @pytest.mark.asyncio
    async def test_create_indexes(self, clean_db: AsyncIOMotorDatabase, monkeypatch):
        """Test that database indexes are created correctly"""
        # `create_indexes` awaits `get_database()` desde los globales de su
        # propio módulo, así que el fake debe ser asíncrono.
        async def fake_get_database():
            return clean_db

        monkeypatch.setattr("app.core.database.get_database", fake_get_database)

        await create_indexes()

        # Check that indexes were created for planificaciones collection
        planificaciones_indexes = await clean_db.planificaciones.list_indexes().to_list(None)
        index_names = [idx['name'] for idx in planificaciones_indexes]

        # Should have default _id index plus our custom indexes
        assert len(index_names) >= 6  # _id + 6 custom indexes
        assert any('docente_id' in name for name in index_names)
        assert any('area_conocimiento' in name for name in index_names)
        assert any('grado' in name for name in index_names)

        # Check plantillas collection indexes
        plantillas_indexes = await clean_db.plantillas.list_indexes().to_list(None)
        plantillas_index_names = [idx['name'] for idx in plantillas_indexes]
        assert len(plantillas_index_names) >= 5  # _id + 5 custom indexes

        # Check users collection indexes
        users_indexes = await clean_db.users.list_indexes().to_list(None)
        users_index_names = [idx['name'] for idx in users_indexes]
        assert len(users_index_names) >= 3  # _id + 2 custom indexes
    
    @pytest.mark.asyncio
    async def test_planificacion_crud_operations(self, clean_db: AsyncIOMotorDatabase):
        """Test basic CRUD operations for lesson plans"""
        # Create a test lesson plan
        perfil_estudiante = PerfilEstudiante(
            tipo=TipoEstudiante.REGULAR,
            fortalezas=["Participativo", "Creativo"]
        )
        
        planificacion_data = {
            "titulo": "Test Lesson Plan",
            "area_conocimiento": "Matemáticas",
            "grado": "3°",
            "duracion_minutos": 90,
            "objetivo_general": "This is a test general objective for the lesson",
            "objetivos_especificos": ["Objective 1", "Objective 2"],
            "perfiles_estudiantes": [perfil_estudiante.model_dump()],
            "docente_id": "507f1f77bcf86cd799439011",
            "estado": EstadoPlanificacion.BORRADOR
        }
        
        # Insert the lesson plan
        result = await clean_db.planificaciones.insert_one(planificacion_data)
        assert result.inserted_id is not None
        
        # Retrieve the lesson plan
        retrieved = await clean_db.planificaciones.find_one({"_id": result.inserted_id})
        assert retrieved is not None
        assert retrieved["titulo"] == "Test Lesson Plan"
        assert retrieved["area_conocimiento"] == "Matemáticas"
        assert len(retrieved["objetivos_especificos"]) == 2
        
        # Update the lesson plan
        update_result = await clean_db.planificaciones.update_one(
            {"_id": result.inserted_id},
            {"$set": {"titulo": "Updated Test Lesson Plan"}}
        )
        assert update_result.modified_count == 1
        
        # Verify update
        updated = await clean_db.planificaciones.find_one({"_id": result.inserted_id})
        assert updated["titulo"] == "Updated Test Lesson Plan"
        
        # Delete the lesson plan
        delete_result = await clean_db.planificaciones.delete_one({"_id": result.inserted_id})
        assert delete_result.deleted_count == 1
        
        # Verify deletion
        deleted = await clean_db.planificaciones.find_one({"_id": result.inserted_id})
        assert deleted is None
    
    @pytest.mark.asyncio
    async def test_planificacion_queries(self, clean_db: AsyncIOMotorDatabase):
        """Test common query patterns for lesson plans"""
        # Create multiple test lesson plans
        plans_data = [
            {
                "titulo": "Math Plan 1",
                "area_conocimiento": "Matemáticas",
                "grado": "3°",
                "duracion_minutos": 90,
                "objetivo_general": "Math objective for grade 3",
                "objetivos_especificos": ["Math objective 1"],
                "docente_id": "teacher1",
                "estado": EstadoPlanificacion.BORRADOR
            },
            {
                "titulo": "Science Plan 1",
                "area_conocimiento": "Ciencias",
                "grado": "4°",
                "duracion_minutos": 60,
                "objetivo_general": "Science objective for grade 4",
                "objetivos_especificos": ["Science objective 1"],
                "docente_id": "teacher1",
                "estado": EstadoPlanificacion.APROBADA
            },
            {
                "titulo": "Math Plan 2",
                "area_conocimiento": "Matemáticas",
                "grado": "4°",
                "duracion_minutos": 45,
                "objetivo_general": "Another math objective for grade 4",
                "objetivos_especificos": ["Math objective 2"],
                "docente_id": "teacher2",
                "estado": EstadoPlanificacion.BORRADOR
            }
        ]
        
        # Insert test data
        await clean_db.planificaciones.insert_many(plans_data)
        
        # Test query by teacher
        teacher1_plans = await clean_db.planificaciones.find({"docente_id": "teacher1"}).to_list(None)
        assert len(teacher1_plans) == 2
        
        # Test query by subject area
        math_plans = await clean_db.planificaciones.find({"area_conocimiento": "Matemáticas"}).to_list(None)
        assert len(math_plans) == 2
        
        # Test query by grade
        grade4_plans = await clean_db.planificaciones.find({"grado": "4°"}).to_list(None)
        assert len(grade4_plans) == 2
        
        # Test query by status
        approved_plans = await clean_db.planificaciones.find({"estado": EstadoPlanificacion.APROBADA}).to_list(None)
        assert len(approved_plans) == 1
        
        # Test compound query
        teacher1_math = await clean_db.planificaciones.find({
            "docente_id": "teacher1",
            "area_conocimiento": "Matemáticas"
        }).to_list(None)
        assert len(teacher1_math) == 1
        assert teacher1_math[0]["titulo"] == "Math Plan 1"
    
    @pytest.mark.asyncio
    async def test_regex_search_functionality(self, clean_db: AsyncIOMotorDatabase):
        """Test the $regex search pattern actually used by the repositories.

        mongomock no soporta consultas `$text`; los repositorios de la app
        (planificacion_repository) buscan siempre con `$regex` + `$options`
        sobre título, objetivo general y objetivos específicos, así que ese
        es el patrón que se verifica aquí. La creación del índice de texto
        (que sí soporta mongomock) se mantiene como smoke test.
        """
        # Create indexes first (text index creation is supported by mongomock)
        await clean_db.planificaciones.create_index([("titulo", "text"), ("objetivo_general", "text")])

        # Insert test data with searchable content
        plans_data = [
            {
                "titulo": "Geometric Shapes Introduction",
                "area_conocimiento": "Matemáticas",
                "grado": "3°",
                "duracion_minutos": 90,
                "objetivo_general": "Students will learn to identify and classify basic geometric shapes",
                "objetivos_especificos": ["Identify triangles", "Classify squares"],
                "docente_id": "teacher1",
                "estado": EstadoPlanificacion.BORRADOR
            },
            {
                "titulo": "Plant Biology Basics",
                "area_conocimiento": "Ciencias",
                "grado": "4°",
                "duracion_minutos": 60,
                "objetivo_general": "Understanding plant structure and photosynthesis process",
                "objetivos_especificos": ["Learn plant parts"],
                "docente_id": "teacher1",
                "estado": EstadoPlanificacion.APROBADA
            }
        ]

        await clean_db.planificaciones.insert_many(plans_data)

        search_regex = {"$regex": "geometric", "$options": "i"}

        # Test case-insensitive search in title (repository pattern: $or)
        search_results = await clean_db.planificaciones.find(
            {"$or": [{"titulo": search_regex}]}
        ).to_list(None)

        assert len(search_results) == 1
        assert "Geometric" in search_results[0]["titulo"]

        # Test search in objective
        objective_search = await clean_db.planificaciones.find(
            {"objetivo_general": {"$regex": "photosynthesis", "$options": "i"}}
        ).to_list(None)

        assert len(objective_search) == 1
        assert "Plant Biology" in objective_search[0]["titulo"]

        # Test search inside list field with $elemMatch (repository pattern)
        elem_match_search = await clean_db.planificaciones.find(
            {"objetivos_especificos": {"$elemMatch": {"$regex": "triangles", "$options": "i"}}}
        ).to_list(None)

        assert len(elem_match_search) == 1
        assert "Geometric" in elem_match_search[0]["titulo"]