from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Dict, Any
from datetime import datetime
from .base import BaseDocument
from .enums import TipoPlantilla


class EstructuraPlantilla(BaseModel):
    """Model for template structure"""
    estructura_momentos: Dict[str, Any] = Field(default_factory=dict, description="Structure for class moments")
    actividades_sugeridas: List[Dict[str, Any]] = Field(default_factory=list, description="Suggested activities")
    recursos_sugeridos: List[Dict[str, Any]] = Field(default_factory=list, description="Suggested resources")
    adaptaciones_sugeridas: List[Dict[str, Any]] = Field(default_factory=list, description="Suggested adaptations")
    evaluacion_sugerida: Optional[Dict[str, Any]] = Field(None, description="Suggested evaluation")


class Plantilla(BaseDocument):
    """
    Model for lesson plan templates
    """
    nombre: str = Field(
        ...,
        min_length=5,
        max_length=200,
        description="Template name"
    )
    descripcion: str = Field(
        ...,
        min_length=20,
        description="Template description"
    )
    area_conocimiento: str = Field(
        ...,
        description="Subject area (Mathematics, Science, etc.)"
    )
    grado: str = Field(
        ...,
        description="School grade level"
    )
    tipo: TipoPlantilla = Field(
        ...,
        description="Template type"
    )
    etiquetas: List[str] = Field(
        default_factory=list,
        description="Tags for categorization"
    )
    estructura: EstructuraPlantilla = Field(
        default_factory=EstructuraPlantilla,
        description="Template structure"
    )
    adaptaciones_predefinidas: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Predefined adaptations"
    )
    popularidad: int = Field(
        default=0,
        ge=0,
        description="Popularity score"
    )
    creador_id: Optional[str] = Field(
        None,
        description="ID of the teacher who created the template"
    )
    es_oficial: bool = Field(
        default=False,
        description="Whether this is an official template"
    )
    
    @field_validator('etiquetas')
    @classmethod
    def validar_etiquetas(cls, v):
        """Validate tags"""
        if len(v) > 10:
            raise ValueError("Maximum 10 tags allowed")
        return v
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "nombre": "Clase de introducción a fracciones",
                "descripcion": "Plantilla para introducir el concepto de fracciones a estudiantes de primaria",
                "area_conocimiento": "Matemáticas",
                "grado": "4°",
                "tipo": "general",
                "etiquetas": ["fracciones", "matemáticas", "primaria"],
                "es_oficial": True
            }
        }
    }