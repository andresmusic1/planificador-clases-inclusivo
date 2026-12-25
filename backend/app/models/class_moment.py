from pydantic import BaseModel, Field, model_validator
from typing import List
from .enums import TipoMomento, PrincipioDUA
from .activity import Actividad


class MomentoClase(BaseModel):
    """
    Modelo para representar un momento específico de la clase
    (inicio, desarrollo o cierre).
    """
    tipo: TipoMomento = Field(
        ...,
        description="Tipo de momento de clase"
    )
    duracion_minutos: int = Field(
        ...,
        ge=1,
        le=240,
        description="Duración total del momento en minutos"
    )
    actividades: List[Actividad] = Field(
        default_factory=list,
        description="Lista de actividades que componen este momento"
    )
    principios_dua: List[PrincipioDUA] = Field(
        default_factory=list,
        description="Principios DUA aplicados en este momento de clase"
    )
    recursos_necesarios: List[str] = Field(
        default_factory=list,
        description="Recursos necesarios para este momento de clase"
    )
    objetivos_momento: List[str] = Field(
        default_factory=list,
        description="Objetivos específicos de este momento de clase"
    )
    ajustes_especificos: List[str] = Field(
        default_factory=list,
        description="Ajustes específicos para este momento (opcional, wizard pasos 3-5)"
    )
    retos_enriquecimiento: List[str] = Field(
        default_factory=list,
        description="Retos de enriquecimiento para capacidades/talentos excepcionales (opcional)"
    )
    
    @model_validator(mode='after')
    def validar_momento_clase(self):
        """Valida que haya actividades y que la duración sea coherente"""
        # Validar que haya al menos una actividad
        if not self.actividades:
            raise ValueError("Cada momento de clase debe tener al menos una actividad")
        
        # Validar que la duración total sea coherente con las actividades
        duracion_actividades = sum(act.duracion_minutos for act in self.actividades)
        if abs(self.duracion_minutos - duracion_actividades) > 5:  # Tolerancia de 5 minutos
            raise ValueError(
                f"La duración total ({self.duracion_minutos} min) no coincide con la suma de actividades ({duracion_actividades} min)"
            )
        
        return self
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "tipo": "inicio",
                "duracion_minutos": 15,
                "actividades": [
                    {
                        "nombre": "Saludo y activación",
                        "descripcion": "Saludo grupal y actividad de activación cognitiva",
                        "duracion_minutos": 10,
                        "tipo_actividad": "plenaria",
                        "principios_dua": ["opciones_interes"],
                        "recursos": ["Música de fondo", "Tarjetas visuales"]
                    },
                    {
                        "nombre": "Presentación de objetivos",
                        "descripcion": "Presentación clara de los objetivos de la clase",
                        "duracion_minutos": 5,
                        "tipo_actividad": "plenaria",
                        "principios_dua": ["opciones_comprension"],
                        "recursos": ["Tablero", "Proyector"]
                    }
                ],
                "principios_dua": ["opciones_interes", "opciones_comprension"],
                "recursos_necesarios": ["Música", "Tarjetas", "Tablero", "Proyector"],
                "objetivos_momento": [
                    "Crear ambiente propicio para el aprendizaje",
                    "Establecer expectativas claras"
                ]
            }
        }
    }