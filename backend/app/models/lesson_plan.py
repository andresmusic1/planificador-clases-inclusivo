from pydantic import BaseModel, Field, model_validator
from typing import List, Optional
from datetime import datetime
from .base import BaseDocument
from .enums import (
    EstadoPlanificacion, TipoEvaluacion, TipoRecurso, PrincipioDUA,
    TipoReferenteCurricular, FormatoAccesible
)
from .student import PerfilEstudiante
from .class_moment import MomentoClase


class ReferenteCurricular(BaseModel):
    """
    Modelo para representar un referente curricular colombiano asociado a la
    planificación: Estándares Básicos de Competencia (EBC) o Derechos de
    Aprendizaje (DBA).
    """
    tipo_referente: TipoReferenteCurricular = Field(
        ...,
        description="Tipo de referente: EBC o DBA"
    )
    area: str = Field(
        ...,
        min_length=1,
        description="Área de conocimiento a la que pertenece el referente"
    )
    grado: str = Field(
        ...,
        min_length=1,
        description="Grado escolar al que corresponde el referente"
    )
    codigo: Optional[str] = Field(
        None,
        description="Código del referente (ej. 'T.5.1' para DBA, 'PENS.1.5' para EBC)"
    )
    descripcion: str = Field(
        ...,
        min_length=5,
        description="Descripción o texto del referente curricular"
    )


class Recurso(BaseModel):
    """Modelo para representar un recurso necesario para la clase."""
    nombre: str = Field(..., description="Nombre del recurso")
    tipo: TipoRecurso = Field(..., description="Tipo de recurso")
    descripcion: Optional[str] = Field(None, description="Descripción del recurso")
    cantidad: Optional[int] = Field(1, ge=1, description="Cantidad necesaria")
    disponible: bool = Field(True, description="Indica si el recurso está disponible")
    formatos_accesibles: List[FormatoAccesible] = Field(
        default_factory=list,
        description="Formatos accesibles en los que está disponible el recurso"
    )


class CriterioEvaluacion(BaseModel):
    """Modelo para representar un criterio de evaluación."""
    descripcion: str = Field(..., description="Descripción del criterio")
    peso: float = Field(..., ge=0, le=100, description="Peso porcentual del criterio")
    indicadores: List[str] = Field(default_factory=list, description="Indicadores específicos")


class Evaluacion(BaseModel):
    """Modelo para representar la evaluación de la clase."""
    tipo: TipoEvaluacion = Field(..., description="Tipo de evaluación")
    criterios: List[CriterioEvaluacion] = Field(default_factory=list, description="Criterios de evaluación")
    instrumentos: List[str] = Field(default_factory=list, description="Instrumentos de evaluación")
    adaptaciones_evaluacion: List[str] = Field(default_factory=list, description="Adaptaciones para la evaluación")
    formas_demostrar_aprendizaje: List[str] = Field(
        default_factory=list,
        description="Múltiples formas para que los estudiantes demuestren su aprendizaje (DUA)"
    )


class AdaptacionDUA(BaseModel):
    """Modelo para representar una adaptación basada en principios DUA."""
    principio: PrincipioDUA = Field(..., description="Principio DUA aplicado")
    descripcion: str = Field(..., description="Descripción de la adaptación")
    estudiantes_objetivo: List[str] = Field(default_factory=list, description="Tipos de estudiantes objetivo")
    recursos_adicionales: List[str] = Field(default_factory=list, description="Recursos adicionales necesarios")


class CumplimientoNormativo(BaseModel):
    """Modelo para representar el cumplimiento normativo."""
    decreto_1421: bool = Field(False, description="Cumple con Decreto 1421")
    estandares_basicos: bool = Field(False, description="Cumple con estándares básicos")
    dua_completo: bool = Field(False, description="Aplicación completa de DUA")
    observaciones: List[str] = Field(default_factory=list, description="Observaciones de cumplimiento")


class Planificacion(BaseDocument):
    """
    Modelo principal para representar una planificación de clase inclusiva.
    """
    titulo: str = Field(
        ...,
        min_length=5,
        max_length=200,
        description="Título descriptivo de la planificación"
    )
    area_conocimiento: str = Field(
        ...,
        description="Área de conocimiento (Matemáticas, Ciencias, etc.)"
    )
    grado: str = Field(
        ...,
        description="Grado escolar al que se dirige"
    )
    duracion_minutos: int = Field(
        ...,
        ge=30,
        le=300,
        description="Duración total de la clase en minutos"
    )
    objetivo_general: str = Field(
        ...,
        min_length=20,
        description="Objetivo general de la clase"
    )
    objetivos_especificos: List[str] = Field(
        default_factory=list,
        description="Lista de objetivos específicos"
    )
    referentes_curriculares: List[ReferenteCurricular] = Field(
        default_factory=list,
        description="Referentes curriculares asociados (EBC/DBA)"
    )
    perfiles_estudiantes: List[PerfilEstudiante] = Field(
        default_factory=list,
        description="Perfiles de estudiantes en el aula"
    )
    momento_inicio: Optional[MomentoClase] = Field(
        None,
        description="Momento de inicio de la clase"
    )
    momento_desarrollo: Optional[MomentoClase] = Field(
        None,
        description="Momento de desarrollo de la clase"
    )
    momento_cierre: Optional[MomentoClase] = Field(
        None,
        description="Momento de cierre de la clase"
    )
    recursos: List[Recurso] = Field(
        default_factory=list,
        description="Recursos necesarios para la clase"
    )
    evaluacion: Optional[Evaluacion] = Field(
        None,
        description="Información sobre la evaluación"
    )
    adaptaciones_dua: List[AdaptacionDUA] = Field(
        default_factory=list,
        description="Adaptaciones basadas en principios DUA"
    )
    cumplimiento_normativo: Optional[CumplimientoNormativo] = Field(
        None,
        description="Estado de cumplimiento normativo"
    )
    docente_id: str = Field(
        ...,
        description="ID del docente que creó la planificación"
    )
    estado: EstadoPlanificacion = Field(
        default=EstadoPlanificacion.BORRADOR,
        description="Estado actual de la planificación"
    )
    
    @model_validator(mode='after')
    def validar_consistencia(self):
        """
        Valida la consistencia de la planificación según su estado.

        - **borrador**: permite guardado parcial (autoguardado del wizard).
          Solo se aplican las restricciones básicas de tipo y los límites de
          título/identificación definidos a nivel de campo (``Field``). Los
          objetivos específicos y la coherencia de duraciones NO se exigen
          hasta que la planificación deja de ser borrador.
        - **resto de estados** (en_revision, aprobada, archivada, finalizado):
          validación estricta — se exige al menos un objetivo específico y
          coherencia entre la duración total y la suma de los momentos
          (tolerancia de 10 minutos).
        """
        if self.estado == EstadoPlanificacion.BORRADOR:
            return self

        if not self.objetivos_especificos:
            raise ValueError("Debe haber al menos un objetivo específico")

        momentos = [
            self.momento_inicio,
            self.momento_desarrollo,
            self.momento_cierre
        ]
        momentos_validos = [m for m in momentos if m is not None]

        if momentos_validos:
            duracion_momentos = sum(m.duracion_minutos for m in momentos_validos)
            if abs(self.duracion_minutos - duracion_momentos) > 10:  # Tolerancia de 10 minutos
                raise ValueError(
                    f"La duración total ({self.duracion_minutos} min) no coincide con la suma de momentos ({duracion_momentos} min)"
                )
        return self
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "titulo": "Introducción a las figuras geométricas",
                "area_conocimiento": "Matemáticas",
                "grado": "3°",
                "duracion_minutos": 90,
                "objetivo_general": "Identificar y clasificar figuras geométricas básicas",
                "objetivos_especificos": [
                    "Reconocer triángulos, cuadrados y círculos",
                    "Clasificar figuras por sus características"
                ],
                "docente_id": "507f1f77bcf86cd799439011",
                "estado": "borrador"
            }
        }
    }