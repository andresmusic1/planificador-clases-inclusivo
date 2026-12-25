"""
Models package for the Inclusive Class Planner application.

This package contains all Pydantic models used for data validation,
serialization, and database operations.
"""

from .base import BaseDocument, PyObjectId
from .enums import (
    TipoEstudiante, TipoMomento, TipoActividad, PrincipioDUA,
    EstadoPlanificacion, TipoRecurso, TipoEvaluacion
)
from .student import PerfilEstudiante
from .activity import Actividad, Adaptacion
from .class_moment import MomentoClase
from .lesson_plan import (
    Planificacion, Recurso, CriterioEvaluacion, Evaluacion,
    AdaptacionDUA, CumplimientoNormativo
)
from .api_models import (
    PaginatedResponse, PlanificacionCreate, PlanificacionUpdate,
    PlanificacionResponse, PlanificacionDuplicate, PlanificacionStats,
    PlanificacionFilters
)
from .ai_models import (
    ActivitySuggestionRequest, ActivitySuggestionResponse,
    AdaptationSuggestionRequest, AdaptationSuggestionResponse,
    LessonPlanReviewRequest, LessonPlanReviewResponse,
    ChatRequest, ChatResponse
)
from .validation import (
    ComplianceLevel, ValidationSeverity, ValidationIssue,
    UDLValidationResult, Decree1421ValidationResult, EducationalStandardsValidationResult,
    ComplianceReport, ValidationRequest, ValidationResponse
)
from .curricular_catalog import ReferenteCatalogo, ReferentesMeta

__all__ = [
    # Base classes
    "BaseDocument",
    "PyObjectId",
    
    # Enums
    "TipoEstudiante",
    "TipoMomento", 
    "TipoActividad",
    "PrincipioDUA",
    "EstadoPlanificacion",
    "TipoRecurso",
    "TipoEvaluacion",
    
    # Student models
    "PerfilEstudiante",
    
    # Activity models
    "Actividad",
    "Adaptacion",
    
    # Class moment models
    "MomentoClase",
    
    # Lesson plan models
    "Planificacion",
    "Recurso",
    "CriterioEvaluacion",
    "Evaluacion",
    "AdaptacionDUA",
    "CumplimientoNormativo",
    
    # API models
    "PaginatedResponse",
    "PlanificacionCreate",
    "PlanificacionUpdate",
    "PlanificacionResponse",
    "PlanificacionDuplicate",
    "PlanificacionStats",
    "PlanificacionFilters",
    
    # AI models
    "ActivitySuggestionRequest",
    "ActivitySuggestionResponse",
    "AdaptationSuggestionRequest",
    "AdaptationSuggestionResponse",
    "LessonPlanReviewRequest",
    "LessonPlanReviewResponse",
    "ChatRequest",
    "ChatResponse",
    
    # Validation models
    "ComplianceLevel",
    "ValidationSeverity",
    "ValidationIssue",
    "UDLValidationResult",
    "Decree1421ValidationResult",
    "EducationalStandardsValidationResult",
    "ComplianceReport",
    "ValidationRequest",
    "ValidationResponse",

    # Curricular catalog (static MEN EBC/DBA reference data)
    "ReferenteCatalogo",
    "ReferentesMeta",
]