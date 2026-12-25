from typing import Optional, List, Dict, Any, Tuple
from datetime import datetime
import re
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from pymongo import ASCENDING, DESCENDING
from app.models.template import Plantilla
from app.models.lesson_plan import Planificacion
from app.models.enums import TipoPlantilla
from app.core.database import get_database


class PlantillaRepository:
    """Repository for template database operations"""
    
    def __init__(self):
        self.collection_name = "plantillas"
    
    async def get_collection(self):
        """Get plantillas collection"""
        db = await get_database()
        return db[self.collection_name]
    
    async def create_plantilla(self, plantilla_data: Plantilla) -> Plantilla:
        """Create a new template"""
        collection = await self.get_collection()
        
        # Convert to dict and add timestamps
        plantilla_dict = plantilla_data.model_dump(by_alias=True, exclude={"id"})
        plantilla_dict.update({
            "fecha_creacion": datetime.utcnow(),
            "fecha_modificacion": datetime.utcnow()
        })
        
        result = await collection.insert_one(plantilla_dict)
        plantilla_dict["_id"] = result.inserted_id
        
        return Plantilla(**plantilla_dict)
    
    async def get_plantilla_by_id(self, plantilla_id: str) -> Optional[Plantilla]:
        """Get template by ID"""
        collection = await self.get_collection()
        
        if not ObjectId.is_valid(plantilla_id):
            return None
        
        plantilla_doc = await collection.find_one({"_id": ObjectId(plantilla_id)})
        if plantilla_doc:
            return Plantilla(**plantilla_doc)
        return None
    
    async def get_plantillas(
        self,
        area_conocimiento: Optional[str] = None,
        grado: Optional[str] = None,
        tipo: Optional[TipoPlantilla] = None,
        etiquetas: Optional[List[str]] = None,
        search: Optional[str] = None,
        solo_oficiales: bool = False,
        creador_id: Optional[str] = None,
        skip: int = 0,
        limit: int = 20,
        sort_by: str = "popularidad",
        sort_order: int = -1
    ) -> Tuple[List[Plantilla], int]:
        """
        Get templates with filtering, pagination, and search
        Returns tuple of (plantillas, total_count)
        """
        collection = await self.get_collection()
        
        # Build filter query
        filter_query = {}
        
        if area_conocimiento:
            # Escapar el valor de usuario: evitar inyección de regex y errores
            # por caracteres especiales no válidos en patrones
            filter_query["area_conocimiento"] = {"$regex": re.escape(area_conocimiento), "$options": "i"}
        
        if grado:
            filter_query["grado"] = grado
        
        if tipo:
            filter_query["tipo"] = tipo
        
        if etiquetas and len(etiquetas) > 0:
            filter_query["etiquetas"] = {"$in": etiquetas}
        
        if solo_oficiales:
            filter_query["es_oficial"] = True
        
        if creador_id:
            filter_query["creador_id"] = creador_id
        
        if search:
            # Search in name, description, and tags
            # (valor escapado para evitar inyección de regex)
            search_escaped = re.escape(search)
            search_regex = {"$regex": search_escaped, "$options": "i"}
            filter_query["$or"] = [
                {"nombre": search_regex},
                {"descripcion": search_regex},
                {"etiquetas": {"$elemMatch": {"$regex": search_escaped, "$options": "i"}}}
            ]
        
        # Get total count
        total_count = await collection.count_documents(filter_query)
        
        # Get paginated results
        cursor = collection.find(filter_query)
        cursor = cursor.sort(sort_by, sort_order)
        cursor = cursor.skip(skip).limit(limit)
        
        plantillas = []
        async for doc in cursor:
            plantillas.append(Plantilla(**doc))
        
        return plantillas, total_count
    
    async def update_plantilla(
        self, 
        plantilla_id: str, 
        plantilla_data: Plantilla
    ) -> Optional[Plantilla]:
        """Update template"""
        collection = await self.get_collection()
        
        if not ObjectId.is_valid(plantilla_id):
            return None
        
        # Convert to dict and update modification timestamp
        update_data = plantilla_data.model_dump(by_alias=True, exclude={"id", "fecha_creacion"})
        update_data["fecha_modificacion"] = datetime.utcnow()
        
        result = await collection.update_one(
            {"_id": ObjectId(plantilla_id)},
            {"$set": update_data}
        )
        
        if result.modified_count > 0:
            return await self.get_plantilla_by_id(plantilla_id)
        
        return None
    
    async def delete_plantilla(self, plantilla_id: str) -> bool:
        """Delete template"""
        collection = await self.get_collection()
        
        if not ObjectId.is_valid(plantilla_id):
            return False
        
        result = await collection.delete_one({"_id": ObjectId(plantilla_id)})
        return result.deleted_count > 0
    
    async def increment_popularity(self, plantilla_id: str, increment: int = 1) -> bool:
        """Increment template popularity"""
        collection = await self.get_collection()
        
        if not ObjectId.is_valid(plantilla_id):
            return False
        
        result = await collection.update_one(
            {"_id": ObjectId(plantilla_id)},
            {"$inc": {"popularidad": increment}}
        )
        
        return result.modified_count > 0
    
    async def create_from_planificacion(
        self,
        planificacion: Planificacion,
        nombre: str,
        descripcion: str,
        tipo: TipoPlantilla,
        etiquetas: List[str],
        incluir_adaptaciones: bool = True,
        creador_id: Optional[str] = None
    ) -> Optional[Plantilla]:
        """Create a template from an existing lesson plan"""
        # Extract structure from planificacion
        estructura = {
            "estructura_momentos": {
                "inicio": planificacion.momento_inicio.model_dump() if planificacion.momento_inicio else None,
                "desarrollo": planificacion.momento_desarrollo.model_dump() if planificacion.momento_desarrollo else None,
                "cierre": planificacion.momento_cierre.model_dump() if planificacion.momento_cierre else None
            },
            "actividades_sugeridas": [],
            "recursos_sugeridos": [r.model_dump() for r in planificacion.recursos] if planificacion.recursos else [],
            "evaluacion_sugerida": planificacion.evaluacion.model_dump() if planificacion.evaluacion else None
        }
        
        # Extract activities from moments
        for momento in [planificacion.momento_inicio, planificacion.momento_desarrollo, planificacion.momento_cierre]:
            if momento and momento.actividades:
                for actividad in momento.actividades:
                    estructura["actividades_sugeridas"].append(actividad.model_dump())
        
        # Create template
        plantilla = Plantilla(
            nombre=nombre,
            descripcion=descripcion,
            area_conocimiento=planificacion.area_conocimiento,
            grado=planificacion.grado,
            tipo=tipo,
            etiquetas=etiquetas,
            estructura=estructura,
            adaptaciones_predefinidas=[] if not incluir_adaptaciones else [
                a.model_dump() for a in planificacion.adaptaciones_dua
            ],
            creador_id=creador_id or planificacion.docente_id,
            es_oficial=False
        )
        
        return await self.create_plantilla(plantilla)
    
    async def get_plantillas_by_area(
        self,
        area_conocimiento: str,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[Plantilla], int]:
        """Get templates by subject area with pagination"""
        return await self.get_plantillas(
            area_conocimiento=area_conocimiento,
            skip=skip,
            limit=limit
        )
    
    async def get_plantillas_by_grado(
        self,
        grado: str,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[Plantilla], int]:
        """Get templates by grade level with pagination"""
        return await self.get_plantillas(
            grado=grado,
            skip=skip,
            limit=limit
        )
    
    async def search_plantillas(
        self,
        search_term: str,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[Plantilla], int]:
        """Search templates by text"""
        return await self.get_plantillas(
            search=search_term,
            skip=skip,
            limit=limit
        )
    
    async def get_plantillas_by_etiquetas(
        self,
        etiquetas: List[str],
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[Plantilla], int]:
        """Get templates by tags with pagination"""
        return await self.get_plantillas(
            etiquetas=etiquetas,
            skip=skip,
            limit=limit
        )


# Create repository instance
plantilla_repository = PlantillaRepository()