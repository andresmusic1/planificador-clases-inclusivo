from typing import Optional, List, Dict, Any
from datetime import datetime
import re
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from pymongo import ASCENDING, DESCENDING
from app.models.lesson_plan import Planificacion
from app.models.enums import EstadoPlanificacion
from app.core.database import get_database


class PlanificacionRepository:
    """Repository for lesson plan database operations"""
    
    def __init__(self):
        self.collection_name = "planificaciones"
    
    async def get_collection(self):
        """Get planificaciones collection"""
        db = await get_database()
        return db[self.collection_name]
    
    async def create_planificacion(self, planificacion_data: Planificacion) -> Planificacion:
        """Create a new lesson plan"""
        collection = await self.get_collection()
        
        # Convert to dict and add timestamps
        planificacion_dict = planificacion_data.model_dump(by_alias=True, exclude={"id"})
        planificacion_dict.update({
            "fecha_creacion": datetime.utcnow(),
            "fecha_modificacion": datetime.utcnow()
        })
        
        result = await collection.insert_one(planificacion_dict)
        planificacion_dict["_id"] = result.inserted_id
        
        return Planificacion(**planificacion_dict)
    
    async def get_planificacion_by_id(self, planificacion_id: str) -> Optional[Planificacion]:
        """Get lesson plan by ID"""
        collection = await self.get_collection()
        
        if not ObjectId.is_valid(planificacion_id):
            return None
        
        planificacion_doc = await collection.find_one({"_id": ObjectId(planificacion_id)})
        if planificacion_doc:
            return Planificacion(**planificacion_doc)
        return None
    
    async def get_planificaciones(
        self,
        docente_id: Optional[str] = None,
        area_conocimiento: Optional[str] = None,
        grado: Optional[str] = None,
        estado: Optional[EstadoPlanificacion] = None,
        search: Optional[str] = None,
        skip: int = 0,
        limit: int = 20,
        sort_by: str = "fecha_modificacion",
        sort_order: int = -1
    ) -> tuple[List[Planificacion], int]:
        """
        Get lesson plans with filtering, pagination, and search
        Returns tuple of (planificaciones, total_count)
        """
        collection = await self.get_collection()
        
        # Build filter query
        filter_query = {}
        
        if docente_id:
            filter_query["docente_id"] = docente_id
        
        if area_conocimiento:
            # Escapar el valor de usuario: evitar inyección de regex y errores
            # por caracteres especiales no válidos en patrones
            filter_query["area_conocimiento"] = {"$regex": re.escape(area_conocimiento), "$options": "i"}
        
        if grado:
            filter_query["grado"] = grado
        
        if estado:
            filter_query["estado"] = estado
        
        if search:
            # Search in title, general objective, and specific objectives
            # (valor escapado para evitar inyección de regex)
            search_escaped = re.escape(search)
            search_regex = {"$regex": search_escaped, "$options": "i"}
            filter_query["$or"] = [
                {"titulo": search_regex},
                {"objetivo_general": search_regex},
                {"objetivos_especificos": {"$elemMatch": {"$regex": search_escaped, "$options": "i"}}}
            ]
        
        # Get total count
        total_count = await collection.count_documents(filter_query)
        
        # Get paginated results
        cursor = collection.find(filter_query)
        cursor = cursor.sort(sort_by, sort_order)
        cursor = cursor.skip(skip).limit(limit)
        
        planificaciones = []
        async for doc in cursor:
            planificaciones.append(Planificacion(**doc))
        
        return planificaciones, total_count
    
    async def update_planificacion(
        self, 
        planificacion_id: str, 
        planificacion_data: Planificacion
    ) -> Optional[Planificacion]:
        """Update lesson plan"""
        collection = await self.get_collection()
        
        if not ObjectId.is_valid(planificacion_id):
            return None
        
        # Convert to dict and update modification timestamp
        update_data = planificacion_data.model_dump(by_alias=True, exclude={"id", "fecha_creacion"})
        update_data["fecha_modificacion"] = datetime.utcnow()
        
        await collection.update_one(
            {"_id": ObjectId(planificacion_id)},
            {"$set": update_data}
        )
        
        # PUT idempotente: devolver siempre el estado más reciente, incluso
        # cuando no hubo cambios (modified_count == 0), para que el endpoint
        # no responda 500 en una actualización sin modificaciones.
        return await self.get_planificacion_by_id(planificacion_id)
    
    async def delete_planificacion(self, planificacion_id: str) -> bool:
        """Delete lesson plan"""
        collection = await self.get_collection()
        
        if not ObjectId.is_valid(planificacion_id):
            return False
        
        result = await collection.delete_one({"_id": ObjectId(planificacion_id)})
        return result.deleted_count > 0
    
    async def duplicate_planificacion(
        self, 
        planificacion_id: str, 
        new_docente_id: str,
        new_titulo: Optional[str] = None
    ) -> Optional[Planificacion]:
        """Duplicate an existing lesson plan"""
        # Get original lesson plan
        original = await self.get_planificacion_by_id(planificacion_id)
        if not original:
            return None
        
        # Create copy with new data
        planificacion_dict = original.model_dump(exclude={"id", "fecha_creacion", "fecha_modificacion"})
        planificacion_dict["docente_id"] = new_docente_id
        planificacion_dict["estado"] = EstadoPlanificacion.BORRADOR
        
        if new_titulo:
            planificacion_dict["titulo"] = new_titulo
        else:
            planificacion_dict["titulo"] = f"Copia de {original.titulo}"
        
        # Create new lesson plan
        new_planificacion = Planificacion(**planificacion_dict)
        return await self.create_planificacion(new_planificacion)
    
    async def get_planificaciones_by_docente(
        self, 
        docente_id: str, 
        skip: int = 0, 
        limit: int = 20
    ) -> tuple[List[Planificacion], int]:
        """Get lesson plans by teacher with pagination"""
        return await self.get_planificaciones(
            docente_id=docente_id,
            skip=skip,
            limit=limit
        )
    
    async def search_planificaciones(
        self, 
        search_term: str, 
        docente_id: Optional[str] = None,
        skip: int = 0, 
        limit: int = 20
    ) -> tuple[List[Planificacion], int]:
        """Search lesson plans by text"""
        return await self.get_planificaciones(
            docente_id=docente_id,
            search=search_term,
            skip=skip,
            limit=limit
        )
    
    async def get_planificaciones_stats(self, docente_id: str) -> Dict[str, Any]:
        """Get statistics for teacher's lesson plans"""
        collection = await self.get_collection()
        
        pipeline = [
            {"$match": {"docente_id": docente_id}},
            {
                "$group": {
                    "_id": "$estado",
                    "count": {"$sum": 1}
                }
            }
        ]
        
        stats = {"total": 0}
        async for result in collection.aggregate(pipeline):
            estado = result["_id"]
            count = result["count"]
            stats[estado] = count
            stats["total"] += count
        
        return stats


# Create repository instance
planificacion_repository = PlanificacionRepository()