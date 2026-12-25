from pydantic import BaseModel, Field
from typing import List, Optional
from .enums import TipoEstudiante, CategoriaPerfil


class PerfilEstudiante(BaseModel):
    """
    Modelo para representar el perfil de un estudiante con sus características
    y necesidades específicas de aprendizaje.

    Los perfiles son **anónimos** por diseño: no almacenan nombres reales de
    estudiantes (privacidad). Identifican categorías, barreras y ajustes.
    """
    tipo: TipoEstudiante = Field(
        ...,
        description="Tipo de estudiante según sus características principales"
    )
    categoria: CategoriaPerfil = Field(
        default=CategoriaPerfil.REGULAR,
        description="Categoría inclusiva del perfil (Decreto 1421 / DUA)"
    )
    necesidades_especiales: List[str] = Field(
        default_factory=list,
        description="Lista de necesidades especiales identificadas"
    )
    barreras: List[str] = Field(
        default_factory=list,
        description="Barreras para el aprendizaje y la participación identificadas"
    )
    ajustes_razonables: List[str] = Field(
        default_factory=list,
        description="Ajustes razonables asociados al perfil (término Decreto 1421)"
    )
    tiene_piar: Optional[bool] = Field(
        None,
        description="Indica si el estudiante cuenta con PIAR (aplica a categoría discapacidad)"
    )
    adaptaciones_requeridas: List[str] = Field(
        default_factory=list,
        description="Adaptaciones específicas requeridas para este perfil"
    )
    fortalezas: List[str] = Field(
        default_factory=list,
        description="Fortalezas identificadas del estudiante"
    )
    desafios: List[str] = Field(
        default_factory=list,
        description="Desafíos o dificultades específicas"
    )
    descripcion_adicional: Optional[str] = Field(
        None,
        description="Información adicional sobre el perfil del estudiante"
    )
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "tipo": "discapacidad_visual",
                "necesidades_especiales": [
                    "Material en braille",
                    "Descripción verbal de contenido visual"
                ],
                "adaptaciones_requeridas": [
                    "Textos con alto contraste",
                    "Software lector de pantalla",
                    "Ubicación preferencial en el aula"
                ],
                "fortalezas": [
                    "Excelente memoria auditiva",
                    "Alta concentración"
                ],
                "desafios": [
                    "Acceso a material visual",
                    "Navegación espacial"
                ],
                "descripcion_adicional": "Estudiante con ceguera total desde nacimiento"
            }
        }
    }