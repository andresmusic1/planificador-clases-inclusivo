from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from .enums import TipoPlantilla
from .template import Plantilla, EstructuraPlantilla


class PlantillaCreate(BaseModel):
    """Model for creating a new template"""
    nombre: str = Field(..., min_length=5, max_length=200)
    descripcion: str = Field(..., min_length=20)
    area_conocimiento: str = Field(...)
    grado: str = Field(...)
    tipo: TipoPlantilla = Field(...)
    etiquetas: List[str] = Field(default_factory=list)
    estructura: Optional[Dict[str, Any]] = None
    adaptaciones_predefinidas: Optional[List[Dict[str, Any]]] = None


class PlantillaUpdate(BaseModel):
    """Model for updating a template"""
    nombre: Optional[str] = Field(None, min_length=5, max_length=200)
    descripcion: Optional[str] = Field(None, min_length=20)
    area_conocimiento: Optional[str] = None
    grado: Optional[str] = None
    tipo: Optional[TipoPlantilla] = None
    etiquetas: Optional[List[str]] = None
    estructura: Optional[Dict[str, Any]] = None
    adaptaciones_predefinidas: Optional[List[Dict[str, Any]]] = None


class PlantillaResponse(BaseModel):
    """Model for template response"""
    id: str
    nombre: str
    descripcion: str
    area_conocimiento: str
    grado: str
    tipo: TipoPlantilla
    etiquetas: List[str]
    popularidad: int
    creador_id: Optional[str] = None
    es_oficial: bool
    fecha_creacion: datetime
    fecha_modificacion: datetime
    
    @classmethod
    def from_plantilla(cls, plantilla: Plantilla):
        """Create response from Plantilla model"""
        return cls(
            id=str(plantilla.id),
            nombre=plantilla.nombre,
            descripcion=plantilla.descripcion,
            area_conocimiento=plantilla.area_conocimiento,
            grado=plantilla.grado,
            tipo=plantilla.tipo,
            etiquetas=plantilla.etiquetas,
            popularidad=plantilla.popularidad,
            creador_id=plantilla.creador_id,
            es_oficial=plantilla.es_oficial,
            fecha_creacion=plantilla.fecha_creacion,
            fecha_modificacion=plantilla.fecha_modificacion
        )


class PlantillaDetailResponse(PlantillaResponse):
    """Model for detailed template response"""
    estructura: EstructuraPlantilla
    adaptaciones_predefinidas: List[Dict[str, Any]]
    
    @classmethod
    def from_plantilla(cls, plantilla: Plantilla):
        """Create detailed response from Plantilla model"""
        base = PlantillaResponse.from_plantilla(plantilla)
        return cls(
            **base.model_dump(),
            estructura=plantilla.estructura,
            adaptaciones_predefinidas=plantilla.adaptaciones_predefinidas
        )


class PlantillaFromPlanificacion(BaseModel):
    """Model for creating a template from a lesson plan"""
    nombre: str = Field(..., min_length=5, max_length=200)
    descripcion: str = Field(..., min_length=20)
    tipo: TipoPlantilla = Field(...)
    etiquetas: List[str] = Field(default_factory=list)
    incluir_adaptaciones: bool = Field(default=True)


class PlantillaFilters(BaseModel):
    """Model for template filters"""
    area_conocimiento: Optional[str] = None
    grado: Optional[str] = None
    tipo: Optional[TipoPlantilla] = None
    etiquetas: Optional[List[str]] = None
    search: Optional[str] = None
    solo_oficiales: bool = False
    sort_by: str = Field(default="popularidad")
    sort_order: int = Field(default=-1, ge=-1, le=1)  # -1 for desc, 1 for asc