from pydantic import BaseModel, Field
from typing import Dict, List, Optional
from .enums import TipoReferenteCurricular


class ReferenteCatalogo(BaseModel):
    """
    Entrada del catálogo estático de referentes curriculares MEN (EBC/DBA),
    de solo lectura. Lo sirve el backend (GET /api/v1/referentes) para que
    el wizard (paso 1) permita seleccionarlos en lugar de transcribirlos
    manualmente. A diferencia de `ReferenteCurricular` (que vive dentro de
    cada planificación), esto es dato de referencia institucional.
    """
    tipo: TipoReferenteCurricular = Field(
        ...,
        description="Tipo de referente: EBC (estándar) o DBA (derecho)"
    )
    area: str = Field(
        ...,
        min_length=1,
        description="Área de conocimiento: Matemáticas, Lenguaje o Ciencias Naturales"
    )
    grado: str = Field(
        ...,
        min_length=1,
        description="Grado escolar al que corresponde el referente (1° a 11°)"
    )
    ciclo: Optional[str] = Field(
        None,
        description="Ciclo de grados al que pertenece (ej. '1°-3°', '10°-11°')"
    )
    componente: Optional[str] = Field(
        None,
        description=(
            "Suborganización interna del área: pensamiento matemático "
            "(Matemáticas), factor del lenguaje (Lenguaje) o entorno/disciplina "
            "científica (Ciencias Naturales). None cuando no aplica."
        )
    )
    codigo: Optional[str] = Field(
        None,
        description="Identificador corto del DBA dentro del grado (ej. 'DBA 3'); None en EBC"
    )
    descripcion: str = Field(
        ...,
        min_length=5,
        description="Texto completo del referente curricular (desempeño esperado)"
    )


class ReferentesMeta(BaseModel):
    """
    Opciones de filtro del catálogo MEN, para que el picker del wizard
    construya sus selectores sin duplicar datos en el frontend.
    """
    areas: List[str] = Field(
        ..., description="Áreas disponibles en el catálogo"
    )
    grados: List[str] = Field(
        ..., description="Grados disponibles, en orden numérico (1° a 11°)"
    )
    componentes_por_area: Dict[str, List[str]] = Field(
        ...,
        description="Componentes (pensamientos/factores/entornos/disciplinas) por área"
    )