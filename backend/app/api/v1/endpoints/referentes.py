from fastapi import APIRouter, Query
from typing import List, Optional
from app.models.curricular_catalog import ReferenteCatalogo, ReferentesMeta
from app.models.enums import TipoReferenteCurricular
from app.data import referentes_catalogo

# Catálogo estático de referentes MEN (EBC/DBA): datos de referencia
# institucional, de solo lectura y sin autenticación (a diferencia del
# resto de los endpoints de planificación/plantillas).
router = APIRouter()


@router.get("/meta", response_model=ReferentesMeta)
async def get_referentes_meta():
    """
    Opciones de filtro del catálogo de referentes curriculares MEN.

    Devuelve las áreas disponibles, los grados (1° a 11°, en orden
    numérico) y los componentes por área (pensamientos matemáticos,
    factores del lenguaje, entornos/disciplinas de Ciencias Naturales),
    para que el picker del wizard construya sus selectores.
    """
    return referentes_catalogo.obtener_meta()


@router.get("/", response_model=List[ReferenteCatalogo])
async def get_referentes(
    tipo: Optional[TipoReferenteCurricular] = Query(
        None, description="Filtrar por tipo: 'ebc' o 'dba'"
    ),
    area: Optional[str] = Query(
        None, description="Filtrar por área (ej. 'Matemáticas', 'Lenguaje', 'Ciencias Naturales')"
    ),
    grado: Optional[str] = Query(
        None, description="Filtrar por grado (ej. '5°', '11°')"
    ),
    componente: Optional[str] = Query(
        None, description="Filtrar por componente (ej. 'Numérico', 'Producción', 'Biología')"
    ),
    search: Optional[str] = Query(
        None, description="Búsqueda de texto libre en descripción, componente y código"
    ),
):
    """
    Lista de referentes curriculares MEN (EBC y DBA) del catálogo.

    Catálogo estático de solo lectura (no requiere autenticación ni
    seed previo). Los filtros son opcionales y combinables; el orden de
    aparición es área → grado → componente → tipo.
    """
    return referentes_catalogo.filtrar_referentes(
        tipo=tipo,
        area=area,
        grado=grado,
        componente=componente,
        search=search,
    )