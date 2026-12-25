from fastapi import APIRouter, Depends, Query, status
from typing import List, Optional
from app.models.template import Plantilla
from app.models.template_api_models import (
    PlantillaCreate, PlantillaUpdate, PlantillaResponse, PlantillaDetailResponse,
    PlantillaFromPlanificacion, PlantillaFilters
)
from app.models.api_models import PaginatedResponse
from app.models.enums import TipoPlantilla
from app.repositories.plantilla_repository import plantilla_repository
from app.repositories.planificacion_repository import planificacion_repository
from app.core.dependencies import get_current_user
from app.core.exceptions import (
    AppException, AppValidationError, NotFoundError, ForbiddenError
)
from app.models.user import User

router = APIRouter()


@router.post("/", response_model=PlantillaResponse, status_code=status.HTTP_201_CREATED)
async def create_plantilla(
    plantilla_data: PlantillaCreate,
    current_user: User = Depends(get_current_user)
):
    """
    Create a new template.
    
    - **nombre**: Template name (5-200 characters)
    - **descripcion**: Template description (minimum 20 characters)
    - **area_conocimiento**: Subject area (Mathematics, Science, etc.)
    - **grado**: School grade level
    - **tipo**: Template type (general, especifica, adaptada, proyecto, evaluacion)
    - **etiquetas**: List of tags for categorization
    """
    try:
        # Create Plantilla model with user ID
        # exclude_none: los campos opcionales omitidos (estructura,
        # adaptaciones_predefinidas) no deben llegar como None al modelo,
        # que los tiene con default_factory.
        plantilla = Plantilla(
            **plantilla_data.model_dump(exclude_none=True),
            creador_id=str(current_user.id),
            es_oficial=False  # Only admins can create official templates
        )
        
        # Save to database
        created_plantilla = await plantilla_repository.create_plantilla(plantilla)
        
        return PlantillaResponse.from_plantilla(created_plantilla)
    
    except ValueError as e:
        # Error de reglas de negocio al construir/validar el modelo
        raise AppValidationError(str(e))


@router.get("/", response_model=PaginatedResponse[PlantillaResponse])
async def get_plantillas(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Items per page"),
    area_conocimiento: Optional[str] = Query(None, description="Filter by subject area"),
    grado: Optional[str] = Query(None, description="Filter by grade level"),
    tipo: Optional[TipoPlantilla] = Query(None, description="Filter by template type"),
    etiqueta: Optional[List[str]] = Query(None, description="Filter by tags"),
    search: Optional[str] = Query(None, description="Search in name, description, and tags"),
    solo_oficiales: bool = Query(False, description="Show only official templates"),
    sort_by: str = Query("popularidad", description="Sort field"),
    sort_order: int = Query(-1, ge=-1, le=1, description="Sort order (-1 desc, 1 asc)"),
    current_user: User = Depends(get_current_user)
):
    """
    Get templates with pagination, filtering, and search.
    
    - **page**: Page number (starts from 1)
    - **size**: Number of items per page (1-100)
    - **area_conocimiento**: Filter by subject area
    - **grado**: Filter by grade level
    - **tipo**: Filter by template type
    - **etiqueta**: Filter by tags (can specify multiple)
    - **search**: Search text in name, description, and tags
    - **solo_oficiales**: Show only official templates
    - **sort_by**: Field to sort by (default: popularidad)
    - **sort_order**: Sort order (-1 for descending, 1 for ascending)
    """
    skip = (page - 1) * size
    
    plantillas, total = await plantilla_repository.get_plantillas(
        area_conocimiento=area_conocimiento,
        grado=grado,
        tipo=tipo,
        etiquetas=etiqueta,
        search=search,
        solo_oficiales=solo_oficiales,
        skip=skip,
        limit=size,
        sort_by=sort_by,
        sort_order=sort_order
    )
    
    # Convert to response models
    response_items = [
        PlantillaResponse.from_plantilla(p) for p in plantillas
    ]
    
    return PaginatedResponse.create(
        items=response_items,
        total=total,
        page=page,
        size=size
    )


@router.get("/by-area/{area}", response_model=PaginatedResponse[PlantillaResponse])
async def get_plantillas_by_area(
    area: str,
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Items per page"),
    current_user: User = Depends(get_current_user)
):
    """
    Get templates by subject area.
    
    - **area**: Subject area to filter by
    - **page**: Page number (starts from 1)
    - **size**: Number of items per page (1-100)
    """
    skip = (page - 1) * size
    
    plantillas, total = await plantilla_repository.get_plantillas_by_area(
        area_conocimiento=area,
        skip=skip,
        limit=size
    )
    
    # Convert to response models
    response_items = [
        PlantillaResponse.from_plantilla(p) for p in plantillas
    ]
    
    return PaginatedResponse.create(
        items=response_items,
        total=total,
        page=page,
        size=size
    )


@router.get("/by-grado/{grado}", response_model=PaginatedResponse[PlantillaResponse])
async def get_plantillas_by_grado(
    grado: str,
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Items per page"),
    current_user: User = Depends(get_current_user)
):
    """
    Get templates by grade level.
    
    - **grado**: Grade level to filter by
    - **page**: Page number (starts from 1)
    - **size**: Number of items per page (1-100)
    """
    skip = (page - 1) * size
    
    plantillas, total = await plantilla_repository.get_plantillas_by_grado(
        grado=grado,
        skip=skip,
        limit=size
    )
    
    # Convert to response models
    response_items = [
        PlantillaResponse.from_plantilla(p) for p in plantillas
    ]
    
    return PaginatedResponse.create(
        items=response_items,
        total=total,
        page=page,
        size=size
    )


@router.get("/by-etiquetas", response_model=PaginatedResponse[PlantillaResponse])
async def get_plantillas_by_etiquetas(
    etiquetas: List[str] = Query(..., description="Tags to filter by"),
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Items per page"),
    current_user: User = Depends(get_current_user)
):
    """
    Get templates by tags.
    
    - **etiquetas**: List of tags to filter by
    - **page**: Page number (starts from 1)
    - **size**: Number of items per page (1-100)
    """
    skip = (page - 1) * size
    
    plantillas, total = await plantilla_repository.get_plantillas_by_etiquetas(
        etiquetas=etiquetas,
        skip=skip,
        limit=size
    )
    
    # Convert to response models
    response_items = [
        PlantillaResponse.from_plantilla(p) for p in plantillas
    ]
    
    return PaginatedResponse.create(
        items=response_items,
        total=total,
        page=page,
        size=size
    )


@router.get("/{plantilla_id}", response_model=PlantillaDetailResponse)
async def get_plantilla(
    plantilla_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Get a specific template by ID.
    
    Returns the complete template with all details.
    """
    plantilla = await plantilla_repository.get_plantilla_by_id(plantilla_id)
    
    if not plantilla:
        raise NotFoundError("Template not found")
    
    # Increment popularity when template is viewed
    await plantilla_repository.increment_popularity(plantilla_id)
    
    return PlantillaDetailResponse.from_plantilla(plantilla)


@router.put("/{plantilla_id}", response_model=PlantillaResponse)
async def update_plantilla(
    plantilla_id: str,
    plantilla_data: PlantillaUpdate,
    current_user: User = Depends(get_current_user)
):
    """
    Update a template.
    
    Only the template creator can update it.
    Partial updates are supported - only provided fields will be updated.
    """
    # Get existing template
    existing_plantilla = await plantilla_repository.get_plantilla_by_id(plantilla_id)
    
    if not existing_plantilla:
        raise NotFoundError("Template not found")
    
    # Check ownership
    if existing_plantilla.creador_id != str(current_user.id):
        raise ForbiddenError("Not authorized to update this template")
    
    try:
        # Update only provided fields
        update_data = plantilla_data.model_dump(exclude_unset=True)
        
        # Create updated plantilla
        updated_fields = existing_plantilla.model_dump()
        updated_fields.update(update_data)
        
        updated_plantilla = Plantilla(**updated_fields)
        
        # Save to database
        result = await plantilla_repository.update_plantilla(
            plantilla_id, updated_plantilla
        )
        
        if not result:
            raise AppException("Error updating template")
        
        return PlantillaResponse.from_plantilla(result)
    
    except ValueError as e:
        # Error de reglas de negocio al reconstruir/validar el modelo
        raise AppValidationError(str(e))


@router.delete("/{plantilla_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_plantilla(
    plantilla_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Delete a template.
    
    Only the template creator can delete it.
    This is a permanent deletion.
    """
    # Get existing template
    existing_plantilla = await plantilla_repository.get_plantilla_by_id(plantilla_id)
    
    if not existing_plantilla:
        raise NotFoundError("Template not found")
    
    # Check ownership
    if existing_plantilla.creador_id != str(current_user.id):
        raise ForbiddenError("Not authorized to delete this template")
    
    success = await plantilla_repository.delete_plantilla(plantilla_id)
    
    if not success:
        raise AppException("Error deleting template")


@router.post(
    "/from-planificacion/{planificacion_id}",
    response_model=PlantillaResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_plantilla_from_planificacion(
    planificacion_id: str,
    plantilla_data: PlantillaFromPlanificacion,
    current_user: User = Depends(get_current_user)
):
    """
    Create a template from an existing lesson plan.
    
    - **nombre**: Template name (5-200 characters)
    - **descripcion**: Template description (minimum 20 characters)
    - **tipo**: Template type
    - **etiquetas**: List of tags for categorization
    - **incluir_adaptaciones**: Whether to include adaptations from the lesson plan
    """
    # Check if original lesson plan exists
    planificacion = await planificacion_repository.get_planificacion_by_id(planificacion_id)
    
    if not planificacion:
        raise NotFoundError("Lesson plan not found")
    
    # Check ownership (user can only create templates from their own lesson plans)
    if planificacion.docente_id != str(current_user.id):
        raise ForbiddenError("Not authorized to create template from this lesson plan")
    
    try:
        # Create template from lesson plan
        plantilla = await plantilla_repository.create_from_planificacion(
            planificacion=planificacion,
            nombre=plantilla_data.nombre,
            descripcion=plantilla_data.descripcion,
            tipo=plantilla_data.tipo,
            etiquetas=plantilla_data.etiquetas,
            incluir_adaptaciones=plantilla_data.incluir_adaptaciones,
            creador_id=str(current_user.id)
        )
        
        if not plantilla:
            raise AppException("Error creating template from lesson plan")
        
        return PlantillaResponse.from_plantilla(plantilla)
    
    except ValueError as e:
        # Error de reglas de negocio al construir la plantilla
        raise AppValidationError(str(e))