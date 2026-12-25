from fastapi import APIRouter, Depends, Query, status
from typing import List, Optional
from app.models.lesson_plan import Planificacion
from app.models.api_models import (
    PlanificacionCreate, PlanificacionUpdate, PlanificacionResponse,
    PlanificacionDuplicate, PlanificacionStats, PaginatedResponse
)
from app.models.enums import EstadoPlanificacion
from app.repositories.planificacion_repository import planificacion_repository
from app.core.dependencies import get_current_user
from app.core.exceptions import (
    AppException, AppValidationError, NotFoundError, ForbiddenError
)
from app.models.user import User

router = APIRouter()


@router.post("/", response_model=PlanificacionResponse, status_code=status.HTTP_201_CREATED)
async def create_planificacion(
    planificacion_data: PlanificacionCreate,
    current_user: User = Depends(get_current_user)
):
    """
    Create a new lesson plan.
    
    - **titulo**: Descriptive title for the lesson plan (5-200 characters)
    - **area_conocimiento**: Subject area (Mathematics, Science, etc.)
    - **grado**: School grade level
    - **duracion_minutos**: Total class duration in minutes (30-300)
    - **objetivo_general**: General objective of the class (minimum 20 characters)
    - **objetivos_especificos**: List of specific objectives
    """
    try:
        # Create Planificacion model with user ID
        planificacion = Planificacion(
            **planificacion_data.model_dump(),
            docente_id=str(current_user.id)
        )
        
        # Save to database
        created_planificacion = await planificacion_repository.create_planificacion(planificacion)
        
        return PlanificacionResponse.from_planificacion(created_planificacion)
    
    except ValueError as e:
        # Error de reglas de negocio al construir/validar el modelo
        raise AppValidationError(str(e))


@router.get("/", response_model=PaginatedResponse[PlanificacionResponse])
async def get_planificaciones(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Items per page"),
    area_conocimiento: Optional[str] = Query(None, description="Filter by subject area"),
    grado: Optional[str] = Query(None, description="Filter by grade level"),
    estado: Optional[EstadoPlanificacion] = Query(None, description="Filter by status"),
    search: Optional[str] = Query(None, description="Search in title and objectives"),
    sort_by: str = Query("fecha_modificacion", description="Sort field"),
    sort_order: int = Query(-1, ge=-1, le=1, description="Sort order (-1 desc, 1 asc)"),
    current_user: User = Depends(get_current_user)
):
    """
    Get lesson plans with pagination, filtering, and search.
    
    - **page**: Page number (starts from 1)
    - **size**: Number of items per page (1-100)
    - **area_conocimiento**: Filter by subject area
    - **grado**: Filter by grade level
    - **estado**: Filter by lesson plan status
    - **search**: Search text in title and objectives
    - **sort_by**: Field to sort by (default: fecha_modificacion)
    - **sort_order**: Sort order (-1 for descending, 1 for ascending)
    """
    skip = (page - 1) * size
    
    planificaciones, total = await planificacion_repository.get_planificaciones(
        docente_id=str(current_user.id),
        area_conocimiento=area_conocimiento,
        grado=grado,
        estado=estado,
        search=search,
        skip=skip,
        limit=size,
        sort_by=sort_by,
        sort_order=sort_order
    )
    
    # Convert to response models
    response_items = [
        PlanificacionResponse.from_planificacion(p) for p in planificaciones
    ]
    
    return PaginatedResponse.create(
        items=response_items,
        total=total,
        page=page,
        size=size
    )


@router.get("/stats", response_model=PlanificacionStats)
async def get_planificaciones_stats(
    current_user: User = Depends(get_current_user)
):
    """
    Get statistics for current user's lesson plans.
    
    Returns count of lesson plans by status and total count.
    """
    stats = await planificacion_repository.get_planificaciones_stats(str(current_user.id))
    
    return PlanificacionStats(
        total=stats.get("total", 0),
        borrador=stats.get("borrador", 0),
        en_revision=stats.get("en_revision", 0),
        aprobada=stats.get("aprobada", 0),
        archivada=stats.get("archivada", 0),
        finalizado=stats.get("finalizado", 0)
    )


@router.get("/{planificacion_id}", response_model=Planificacion, response_model_by_alias=False)
async def get_planificacion(
    planificacion_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Get a specific lesson plan by ID.
    
    Returns the complete lesson plan with all details.
    """
    planificacion = await planificacion_repository.get_planificacion_by_id(planificacion_id)
    
    if not planificacion:
        raise NotFoundError("Lesson plan not found")
    
    # Check if user owns this lesson plan
    if planificacion.docente_id != str(current_user.id):
        raise ForbiddenError("Not authorized to access this lesson plan")
    
    return planificacion


@router.put("/{planificacion_id}", response_model=PlanificacionResponse)
async def update_planificacion(
    planificacion_id: str,
    planificacion_data: PlanificacionUpdate,
    current_user: User = Depends(get_current_user)
):
    """
    Update a lesson plan.
    
    Only the lesson plan owner can update it.
    Partial updates are supported - only provided fields will be updated.
    """
    # Get existing lesson plan
    existing_planificacion = await planificacion_repository.get_planificacion_by_id(planificacion_id)
    
    if not existing_planificacion:
        raise NotFoundError("Lesson plan not found")
    
    # Check ownership
    if existing_planificacion.docente_id != str(current_user.id):
        raise ForbiddenError("Not authorized to update this lesson plan")
    
    try:
        # Update only provided fields
        update_data = planificacion_data.model_dump(exclude_unset=True)
        
        # Create updated planificacion
        updated_fields = existing_planificacion.model_dump()
        updated_fields.update(update_data)
        
        updated_planificacion = Planificacion(**updated_fields)
        
        # Save to database
        result = await planificacion_repository.update_planificacion(
            planificacion_id, updated_planificacion
        )
        
        if not result:
            raise AppException("Error updating lesson plan")
        
        return PlanificacionResponse.from_planificacion(result)
    
    except ValueError as e:
        # Error de reglas de negocio al reconstruir/validar el modelo
        raise AppValidationError(str(e))


@router.delete("/{planificacion_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_planificacion(
    planificacion_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Delete a lesson plan.
    
    Only the lesson plan owner can delete it.
    This is a permanent deletion.
    """
    # Get existing lesson plan
    existing_planificacion = await planificacion_repository.get_planificacion_by_id(planificacion_id)
    
    if not existing_planificacion:
        raise NotFoundError("Lesson plan not found")
    
    # Check ownership
    if existing_planificacion.docente_id != str(current_user.id):
        raise ForbiddenError("Not authorized to delete this lesson plan")
    
    success = await planificacion_repository.delete_planificacion(planificacion_id)
    
    if not success:
        raise AppException("Error deleting lesson plan")


@router.post("/{planificacion_id}/duplicate", response_model=PlanificacionResponse)
async def duplicate_planificacion(
    planificacion_id: str,
    duplicate_data: PlanificacionDuplicate,
    current_user: User = Depends(get_current_user)
):
    """
    Duplicate an existing lesson plan.
    
    Creates a copy of the lesson plan with a new title and sets status to 'borrador'.
    The current user becomes the owner of the duplicated lesson plan.
    """
    # Check if original lesson plan exists
    original_planificacion = await planificacion_repository.get_planificacion_by_id(planificacion_id)
    
    if not original_planificacion:
        raise NotFoundError("Lesson plan not found")
    
    # Check ownership (user can only duplicate their own lesson plans)
    if original_planificacion.docente_id != str(current_user.id):
        raise ForbiddenError("Not authorized to duplicate this lesson plan")
    
    # Duplicate the lesson plan
    duplicated_planificacion = await planificacion_repository.duplicate_planificacion(
        planificacion_id=planificacion_id,
        new_docente_id=str(current_user.id),
        new_titulo=duplicate_data.nuevo_titulo
    )
    
    if not duplicated_planificacion:
        raise AppException("Error duplicating lesson plan")
    
    return PlanificacionResponse.from_planificacion(duplicated_planificacion)