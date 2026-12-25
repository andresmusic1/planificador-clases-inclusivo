from pydantic import BaseModel, Field
from typing import List, Optional, Generic, TypeVar
from datetime import datetime
from .lesson_plan import (
    Planificacion, Recurso, Evaluacion, AdaptacionDUA,
    CumplimientoNormativo, ReferenteCurricular
)
from .class_moment import MomentoClase
from .student import PerfilEstudiante
from .enums import EstadoPlanificacion

T = TypeVar('T')


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic paginated response model"""
    items: List[T]
    total: int
    page: int
    size: int
    pages: int
    
    @classmethod
    def create(cls, items: List[T], total: int, page: int, size: int):
        """Create paginated response"""
        pages = (total + size - 1) // size  # Ceiling division
        return cls(
            items=items,
            total=total,
            page=page,
            size=size,
            pages=pages
        )


class PlanificacionCreate(BaseModel):
    """
    Model for creating a new lesson plan.

    Acepta los campos básicos (alta rápida) y, opcionalmente, el payload
    completo del wizard de planificación. Toda planificación creada nace en
    estado ``borrador``; para marcarla ``finalizado`` se usa PUT.
    """
    titulo: str = Field(..., min_length=5, max_length=200)
    area_conocimiento: str = Field(...)
    grado: str = Field(...)
    duracion_minutos: int = Field(..., ge=30, le=300)
    objetivo_general: str = Field(..., min_length=20)
    objetivos_especificos: List[str] = Field(default_factory=list)
    # Campos del wizard (opcionales) — permiten guardar borradores parciales
    referentes_curriculares: List[ReferenteCurricular] = Field(default_factory=list)
    perfiles_estudiantes: List[PerfilEstudiante] = Field(default_factory=list)
    momento_inicio: Optional[MomentoClase] = None
    momento_desarrollo: Optional[MomentoClase] = None
    momento_cierre: Optional[MomentoClase] = None
    recursos: List[Recurso] = Field(default_factory=list)
    evaluacion: Optional[Evaluacion] = None
    adaptaciones_dua: List[AdaptacionDUA] = Field(default_factory=list)
    cumplimiento_normativo: Optional[CumplimientoNormativo] = None


class PlanificacionUpdate(BaseModel):
    """
    Model for updating a lesson plan.

    Soporta actualizaciones parciales (solo se envían los campos a cambiar) y
    el payload completo del wizard. El merge se hace con ``exclude_unset``,
    por lo que los campos omitidos conservan su valor existente.
    """
    titulo: Optional[str] = Field(None, min_length=5, max_length=200)
    area_conocimiento: Optional[str] = None
    grado: Optional[str] = None
    duracion_minutos: Optional[int] = Field(None, ge=30, le=300)
    objetivo_general: Optional[str] = Field(None, min_length=20)
    objetivos_especificos: Optional[List[str]] = None
    estado: Optional[EstadoPlanificacion] = None
    # Campos del wizard (opcionales)
    referentes_curriculares: Optional[List[ReferenteCurricular]] = None
    perfiles_estudiantes: Optional[List[PerfilEstudiante]] = None
    momento_inicio: Optional[MomentoClase] = None
    momento_desarrollo: Optional[MomentoClase] = None
    momento_cierre: Optional[MomentoClase] = None
    recursos: Optional[List[Recurso]] = None
    evaluacion: Optional[Evaluacion] = None
    adaptaciones_dua: Optional[List[AdaptacionDUA]] = None
    cumplimiento_normativo: Optional[CumplimientoNormativo] = None


class PlanificacionPayload(BaseModel):
    """
    Planificación completa sin datos de persistencia (id, docente_id, estado,
    fechas). Se usa en ``POST /validation/validate-payload`` para validar
    borradores del wizard que aún no están guardados.

    Al construirla en el endpoint se asigna ``docente_id`` del usuario
    autenticado y ``estado=borrador``, por lo que la validación estricta no
    bloquea borradores parciales.
    """
    titulo: str = Field(..., min_length=5, max_length=200)
    area_conocimiento: str = Field(...)
    grado: str = Field(...)
    duracion_minutos: int = Field(..., ge=30, le=300)
    objetivo_general: str = Field(..., min_length=20)
    objetivos_especificos: List[str] = Field(default_factory=list)
    referentes_curriculares: List[ReferenteCurricular] = Field(default_factory=list)
    perfiles_estudiantes: List[PerfilEstudiante] = Field(default_factory=list)
    momento_inicio: Optional[MomentoClase] = None
    momento_desarrollo: Optional[MomentoClase] = None
    momento_cierre: Optional[MomentoClase] = None
    recursos: List[Recurso] = Field(default_factory=list)
    evaluacion: Optional[Evaluacion] = None
    adaptaciones_dua: List[AdaptacionDUA] = Field(default_factory=list)
    cumplimiento_normativo: Optional[CumplimientoNormativo] = None


class PlanificacionResponse(BaseModel):
    """
    Model for lesson plan response.

    Incluye los campos del wizard (referentes, perfiles, momentos, recursos,
    evaluación, adaptaciones DUA y cumplimiento normativo) con valores por
    defecto, de modo que POST/PUT devuelven la planificación completa sin
   requerir una segunda consulta. Los campos nuevos tienen defaults, por lo
    que las respuestas antiguas siguen siendo compatibles.
    """
    id: str
    titulo: str
    area_conocimiento: str
    grado: str
    duracion_minutos: int
    objetivo_general: str
    objetivos_especificos: List[str]
    docente_id: str
    estado: EstadoPlanificacion
    fecha_creacion: datetime
    fecha_modificacion: datetime
    # Campos del wizard (respuesta completa)
    referentes_curriculares: List[ReferenteCurricular] = Field(default_factory=list)
    perfiles_estudiantes: List[PerfilEstudiante] = Field(default_factory=list)
    momento_inicio: Optional[MomentoClase] = None
    momento_desarrollo: Optional[MomentoClase] = None
    momento_cierre: Optional[MomentoClase] = None
    recursos: List[Recurso] = Field(default_factory=list)
    evaluacion: Optional[Evaluacion] = None
    adaptaciones_dua: List[AdaptacionDUA] = Field(default_factory=list)
    cumplimiento_normativo: Optional[CumplimientoNormativo] = None

    @classmethod
    def from_planificacion(cls, planificacion: Planificacion):
        """Create response from Planificacion model"""
        return cls(
            id=str(planificacion.id),
            titulo=planificacion.titulo,
            area_conocimiento=planificacion.area_conocimiento,
            grado=planificacion.grado,
            duracion_minutos=planificacion.duracion_minutos,
            objetivo_general=planificacion.objetivo_general,
            objetivos_especificos=planificacion.objetivos_especificos,
            docente_id=planificacion.docente_id,
            estado=planificacion.estado,
            fecha_creacion=planificacion.fecha_creacion,
            fecha_modificacion=planificacion.fecha_modificacion,
            referentes_curriculares=planificacion.referentes_curriculares,
            perfiles_estudiantes=planificacion.perfiles_estudiantes,
            momento_inicio=planificacion.momento_inicio,
            momento_desarrollo=planificacion.momento_desarrollo,
            momento_cierre=planificacion.momento_cierre,
            recursos=planificacion.recursos,
            evaluacion=planificacion.evaluacion,
            adaptaciones_dua=planificacion.adaptaciones_dua,
            cumplimiento_normativo=planificacion.cumplimiento_normativo
        )


class PlanificacionDuplicate(BaseModel):
    """Model for duplicating a lesson plan"""
    nuevo_titulo: Optional[str] = Field(None, min_length=5, max_length=200)


class PlanificacionStats(BaseModel):
    """Model for lesson plan statistics"""
    total: int
    borrador: int = 0
    en_revision: int = 0
    aprobada: int = 0
    archivada: int = 0
    finalizado: int = 0


class PlanificacionFilters(BaseModel):
    """Model for lesson plan filters"""
    area_conocimiento: Optional[str] = None
    grado: Optional[str] = None
    estado: Optional[EstadoPlanificacion] = None
    search: Optional[str] = None
    sort_by: str = Field(default="fecha_modificacion")
    sort_order: int = Field(default=-1, ge=-1, le=1)  # -1 for desc, 1 for asc