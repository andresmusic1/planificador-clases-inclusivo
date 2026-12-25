from pydantic import BaseModel, Field
from typing import List, Optional
from .enums import TipoActividad, PrincipioDUA, FaseMEN


class Adaptacion(BaseModel):
    """
    Modelo para representar una adaptación específica para una actividad.
    """
    descripcion: str = Field(
        ...,
        description="Descripción detallada de la adaptación"
    )
    tipo_estudiante: str = Field(
        ...,
        description="Tipo de estudiante al que se dirige la adaptación"
    )
    recursos_adicionales: List[str] = Field(
        default_factory=list,
        description="Recursos adicionales necesarios para la adaptación"
    )


class Actividad(BaseModel):
    """
    Modelo para representar una actividad dentro de un momento de clase.
    """
    nombre: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Nombre descriptivo de la actividad"
    )
    descripcion: str = Field(
        ...,
        min_length=10,
        description="Descripción detallada de la actividad y su desarrollo"
    )
    duracion_minutos: int = Field(
        ...,
        ge=1,
        le=180,
        description="Duración estimada de la actividad en minutos"
    )
    tipo_actividad: TipoActividad = Field(
        ...,
        description="Tipo de actividad según su modalidad de desarrollo"
    )
    fase_men: Optional[FaseMEN] = Field(
        None,
        description="Fase de la secuencia didáctica MEN a la que pertenece la actividad"
    )
    principios_dua: List[PrincipioDUA] = Field(
        default_factory=list,
        description="Principios DUA aplicados en esta actividad"
    )
    adaptaciones: List[Adaptacion] = Field(
        default_factory=list,
        description="Adaptaciones específicas para diferentes tipos de estudiantes"
    )
    recursos: List[str] = Field(
        default_factory=list,
        description="Recursos necesarios para desarrollar la actividad"
    )
    instrucciones: Optional[str] = Field(
        None,
        description="Instrucciones específicas para el desarrollo de la actividad"
    )
    criterios_evaluacion: List[str] = Field(
        default_factory=list,
        description="Criterios para evaluar el desarrollo de la actividad"
    )
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "nombre": "Exploración de conceptos matemáticos",
                "descripcion": "Los estudiantes trabajarán en grupos pequeños para explorar conceptos de geometría usando material manipulativo",
                "duracion_minutos": 30,
                "tipo_actividad": "grupal",
                "principios_dua": ["opciones_percepcion", "opciones_accion_fisica"],
                "adaptaciones": [
                    {
                        "descripcion": "Uso de figuras geométricas con texturas para estudiantes con discapacidad visual",
                        "tipo_estudiante": "discapacidad_visual",
                        "recursos_adicionales": ["Figuras geométricas texturizadas"]
                    }
                ],
                "recursos": ["Figuras geométricas", "Hojas de trabajo", "Reglas"],
                "instrucciones": "Formar grupos de 3-4 estudiantes, distribuir material, guiar exploración",
                "criterios_evaluacion": ["Participación activa", "Identificación correcta de figuras"]
            }
        }
    }