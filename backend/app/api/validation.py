"""
API endpoints for compliance validation.
"""

from fastapi import APIRouter, Depends
from typing import List
import logging
from datetime import datetime

from ..models.validation import ValidationRequest, ValidationResponse, ComplianceReport
from ..models.lesson_plan import Planificacion
from ..models.api_models import PlanificacionPayload
from ..services.validation_service import ComplianceValidationService
from ..repositories.planificacion_repository import PlanificacionRepository
from ..core.dependencies import get_current_user
from ..core.exceptions import AppException, NotFoundError, ForbiddenError, AppValidationError
from ..models.user import User

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/validation", tags=["validation"])

# Initialize services
validation_service = ComplianceValidationService()
planificacion_repo = PlanificacionRepository()


@router.post("/validate", response_model=ValidationResponse)
async def validate_lesson_plan(
    request: ValidationRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Validate a lesson plan for compliance with UDL, Decree 1421, and educational standards.
    """
    start_time = datetime.utcnow()
    
    logger.info(f"Validation request for plan {request.planificacion_id} by user {current_user.id}")
    
    # Get the lesson plan
    planificacion = await planificacion_repo.get_planificacion_by_id(request.planificacion_id)
    if not planificacion:
        raise NotFoundError("Lesson plan not found")
    
    # Check if user has access to this lesson plan
    if planificacion.docente_id != str(current_user.id):
        raise ForbiddenError("Access denied to this lesson plan")
    
    # Perform validation
    compliance_report = validation_service.validate_compliance(planificacion)
    
    end_time = datetime.utcnow()
    processing_time = int((end_time - start_time).total_seconds() * 1000)
    
    logger.info(f"Validation completed for plan {request.planificacion_id} in {processing_time}ms")
    
    return ValidationResponse(
        success=True,
        report=compliance_report,
        processing_time_ms=processing_time
    )


@router.post("/validate-payload", response_model=ValidationResponse)
async def validate_lesson_plan_payload(
    payload: PlanificacionPayload,
    current_user: User = Depends(get_current_user)
):
    """
    Valida una planificación **no guardada** (borrador del wizard) contra DUA,
    Decreto 1421 y estándares educativos.

    A diferencia de ``/validate``, no requiere un ``planificacion_id``
    persistido: recibe el JSON completo del plan en el cuerpo. El plan se
    construye en memoria con ``estado=borrador`` (validación laxa) y
    ``docente_id`` del usuario autenticado, por lo que admite borradores
    parciales. Es el motor del paso 7 del wizard.
    """
    start_time = datetime.utcnow()

    logger.info(f"Payload validation request by user {current_user.id}")

    try:
        planificacion = Planificacion(
            **payload.model_dump(),
            docente_id=str(current_user.id)
        )
    except ValueError as e:
        # Error de reglas de negocio al construir el modelo (p. ej. duraciones)
        raise AppValidationError(str(e))

    compliance_report = validation_service.validate_compliance(planificacion)

    end_time = datetime.utcnow()
    processing_time = int((end_time - start_time).total_seconds() * 1000)

    logger.info(f"Payload validation completed in {processing_time}ms")

    return ValidationResponse(
        success=True,
        report=compliance_report,
        processing_time_ms=processing_time
    )


@router.get("/report/{planificacion_id}", response_model=ComplianceReport)
async def get_compliance_report(
    planificacion_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Get the latest compliance report for a lesson plan.
    """
    logger.info(f"Compliance report request for plan {planificacion_id} by user {current_user.id}")
    
    # Get the lesson plan
    planificacion = await planificacion_repo.get_planificacion_by_id(planificacion_id)
    if not planificacion:
        raise NotFoundError("Lesson plan not found")
    
    # Check if user has access to this lesson plan
    if planificacion.docente_id != str(current_user.id):
        raise ForbiddenError("Access denied to this lesson plan")
    
    # Generate fresh compliance report
    compliance_report = validation_service.validate_compliance(planificacion)
    
    logger.info(f"Compliance report generated for plan {planificacion_id}")
    
    return compliance_report


@router.post("/udl-compliance", response_model=dict)
async def check_udl_compliance(
    planificacion_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Check UDL compliance specifically for a lesson plan.
    """
    logger.info(f"UDL compliance check for plan {planificacion_id} by user {current_user.id}")
    
    # Get the lesson plan
    planificacion = await planificacion_repo.get_planificacion_by_id(planificacion_id)
    if not planificacion:
        raise NotFoundError("Lesson plan not found")
    
    # Check if user has access to this lesson plan
    if planificacion.docente_id != str(current_user.id):
        raise ForbiddenError("Access denied to this lesson plan")
    
    # Perform UDL validation only
    udl_result = validation_service.udl_validator.validate(planificacion)
    
    logger.info(f"UDL compliance check completed for plan {planificacion_id}")
    
    return {
        "planificacion_id": planificacion_id,
        "udl_validation": udl_result.model_dump(mode="json"),
        "timestamp": datetime.utcnow().isoformat()
    }


@router.post("/decree-1421-compliance", response_model=dict)
async def check_decree_1421_compliance(
    planificacion_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Check Decree 1421 compliance specifically for a lesson plan.
    """
    logger.info(f"Decree 1421 compliance check for plan {planificacion_id} by user {current_user.id}")
    
    # Get the lesson plan
    planificacion = await planificacion_repo.get_planificacion_by_id(planificacion_id)
    if not planificacion:
        raise NotFoundError("Lesson plan not found")
    
    # Check if user has access to this lesson plan
    if planificacion.docente_id != str(current_user.id):
        raise ForbiddenError("Access denied to this lesson plan")
    
    # Perform Decree 1421 validation only
    decree_result = validation_service.decree_validator.validate(planificacion)
    
    logger.info(f"Decree 1421 compliance check completed for plan {planificacion_id}")
    
    return {
        "planificacion_id": planificacion_id,
        "decree_1421_validation": decree_result.model_dump(mode="json"),
        "timestamp": datetime.utcnow().isoformat()
    }


@router.post("/educational-standards-compliance", response_model=dict)
async def check_educational_standards_compliance(
    planificacion_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Check educational standards compliance specifically for a lesson plan.
    """
    logger.info(f"Educational standards compliance check for plan {planificacion_id} by user {current_user.id}")
    
    # Get the lesson plan
    planificacion = await planificacion_repo.get_planificacion_by_id(planificacion_id)
    if not planificacion:
        raise NotFoundError("Lesson plan not found")
    
    # Check if user has access to this lesson plan
    if planificacion.docente_id != str(current_user.id):
        raise ForbiddenError("Access denied to this lesson plan")
    
    # Perform educational standards validation only
    standards_result = validation_service.standards_validator.validate(planificacion)
    
    logger.info(f"Educational standards compliance check completed for plan {planificacion_id}")
    
    return {
        "planificacion_id": planificacion_id,
        "educational_standards_validation": standards_result.model_dump(mode="json"),
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/visual-indicators/{planificacion_id}", response_model=dict)
async def get_visual_indicators(
    planificacion_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Get visual indicators data for compliance status display.
    """
    logger.info(f"Visual indicators request for plan {planificacion_id} by user {current_user.id}")
    
    # Get the lesson plan
    planificacion = await planificacion_repo.get_planificacion_by_id(planificacion_id)
    if not planificacion:
        raise NotFoundError("Lesson plan not found")
    
    # Check if user has access to this lesson plan
    if planificacion.docente_id != str(current_user.id):
        raise ForbiddenError("Access denied to this lesson plan")
    
    # Generate compliance report to get visual indicators
    compliance_report = validation_service.validate_compliance(planificacion)
    
    # Generate enhanced visual indicators
    from ..utils.compliance_indicators import ComplianceIndicatorGenerator
    
    enhanced_indicators = {
        "dashboard": ComplianceIndicatorGenerator.generate_dashboard_indicators(compliance_report),
        "progress_bars": ComplianceIndicatorGenerator.generate_progress_bars(compliance_report),
        "issue_cards": ComplianceIndicatorGenerator.generate_issue_cards(compliance_report),
        "action_items": ComplianceIndicatorGenerator.generate_action_items(compliance_report),
        "compliance_badge": ComplianceIndicatorGenerator.generate_compliance_badge(compliance_report.overall_compliance),
        "chart_data": ComplianceIndicatorGenerator.generate_chart_data(compliance_report)
    }
    
    logger.info(f"Enhanced visual indicators generated for plan {planificacion_id}")
    
    return {
        "planificacion_id": planificacion_id,
        "visual_indicators": enhanced_indicators,
        "basic_indicators": compliance_report.visual_indicators,
        "overall_compliance": compliance_report.overall_compliance.value,
        "compliance_score": compliance_report.compliance_score,
        "timestamp": datetime.utcnow().isoformat()
    }
