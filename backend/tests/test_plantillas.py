"""
Integration tests for the templates API (end-to-end over ASGI transport
with a mongomock-backed database, see conftest.py).

Los datos de prueba se crean con el `id` del usuario autenticado
(`test_user`) para respetar la semántica de propiedad:
- PUT/DELETE de plantillas requieren `creador_id == current_user.id`.
- from-planificacion requiere que la planificación sea del usuario (`docente_id`).
"""
import pytest
import pytest_asyncio
from httpx import AsyncClient

from app.models.template import Plantilla, EstructuraPlantilla
from app.models.lesson_plan import Planificacion
from app.models.enums import TipoPlantilla, EstadoPlanificacion
from app.repositories.plantilla_repository import plantilla_repository
from app.repositories.planificacion_repository import planificacion_repository


@pytest_asyncio.fixture
async def test_plantilla(test_user):
    """Create a test template owned by the authenticated user.

    La BD es fresca por test (vía `clean_db` a través de `test_user`),
    así que no se necesita limpieza explícita.
    """
    plantilla = Plantilla(
        nombre="Test Template",
        descripcion="Template for testing purposes",
        area_conocimiento="Matemáticas",
        grado="5°",
        tipo=TipoPlantilla.GENERAL,
        etiquetas=["test", "template"],
        estructura=EstructuraPlantilla(),
        creador_id=test_user[0]["id"],
        es_oficial=False
    )

    return await plantilla_repository.create_plantilla(plantilla)


@pytest_asyncio.fixture
async def test_planificacion(test_user):
    """Create a lesson plan owned by the authenticated user."""
    planificacion = Planificacion(
        titulo="Planificación de prueba",
        area_conocimiento="Matemáticas",
        grado="5°",
        duracion_minutos=90,
        objetivo_general="Los estudiantes reconocerán y operarán con fracciones básicas",
        objetivos_especificos=["Reconocer fracciones unitarias en la recta numérica"],
        docente_id=test_user[0]["id"],
        estado=EstadoPlanificacion.BORRADOR
    )

    return await planificacion_repository.create_planificacion(planificacion)


@pytest.mark.asyncio
async def test_create_plantilla(async_client: AsyncClient, auth_headers):
    """Test creating a template"""
    plantilla_data = {
        "nombre": "Nueva Plantilla",
        "descripcion": "Descripción de la nueva plantilla para pruebas",
        "area_conocimiento": "Matemáticas",
        "grado": "5°",
        "tipo": "general",
        "etiquetas": ["matemáticas", "prueba"]
    }

    response = await async_client.post(
        "/api/v1/plantillas/",
        json=plantilla_data,
        headers=auth_headers
    )

    assert response.status_code == 201
    data = response.json()
    assert data["nombre"] == plantilla_data["nombre"]
    assert data["area_conocimiento"] == plantilla_data["area_conocimiento"]
    assert data["grado"] == plantilla_data["grado"]
    assert data["tipo"] == plantilla_data["tipo"]
    assert set(data["etiquetas"]) == set(plantilla_data["etiquetas"])
    assert data["es_oficial"] is False
    # La plantilla queda asociada al usuario autenticado
    assert data["creador_id"] is not None


@pytest.mark.asyncio
async def test_get_plantillas(async_client: AsyncClient, auth_headers, test_plantilla):
    """Test getting templates with pagination"""
    response = await async_client.get(
        "/api/v1/plantillas/",
        headers=auth_headers
    )

    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert "page" in data
    assert "size" in data
    assert "pages" in data
    assert len(data["items"]) > 0

    # Check if test template is in the list
    template_ids = [item["id"] for item in data["items"]]
    assert str(test_plantilla.id) in template_ids


@pytest.mark.asyncio
async def test_get_plantilla_by_id(async_client: AsyncClient, auth_headers, test_plantilla):
    """Test getting a template by ID"""
    response = await async_client.get(
        f"/api/v1/plantillas/{test_plantilla.id}",
        headers=auth_headers
    )

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == str(test_plantilla.id)
    assert data["nombre"] == test_plantilla.nombre
    assert data["descripcion"] == test_plantilla.descripcion
    assert "estructura" in data


@pytest.mark.asyncio
async def test_update_plantilla(async_client: AsyncClient, auth_headers, test_plantilla):
    """Test updating a template (owner only)"""
    update_data = {
        "nombre": "Updated Template Name",
        "etiquetas": ["updated", "test", "template"]
    }

    response = await async_client.put(
        f"/api/v1/plantillas/{test_plantilla.id}",
        json=update_data,
        headers=auth_headers
    )

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == str(test_plantilla.id)
    assert data["nombre"] == update_data["nombre"]
    assert set(data["etiquetas"]) == set(update_data["etiquetas"])
    assert data["area_conocimiento"] == test_plantilla.area_conocimiento  # Unchanged

@pytest.mark.asyncio
async def test_delete_plantilla(async_client: AsyncClient, auth_headers, test_user):
    """Test deleting a template (creator only)"""
    plantilla = Plantilla(
        nombre="Template to Delete",
        descripcion="This template will be deleted",
        area_conocimiento="Matemáticas",
        grado="5°",
        tipo=TipoPlantilla.GENERAL,
        etiquetas=["test", "delete"],
        estructura=EstructuraPlantilla(),
        creador_id=test_user[0]["id"],
        es_oficial=False
    )

    created = await plantilla_repository.create_plantilla(plantilla)

    response = await async_client.delete(
        f"/api/v1/plantillas/{created.id}",
        headers=auth_headers
    )

    assert response.status_code == 204

    # Verify template is deleted
    deleted_template = await plantilla_repository.get_plantilla_by_id(str(created.id))
    assert deleted_template is None


@pytest.mark.asyncio
async def test_get_plantillas_by_area(async_client: AsyncClient, auth_headers, test_plantilla):
    """Test getting templates by subject area"""
    response = await async_client.get(
        f"/api/v1/plantillas/by-area/{test_plantilla.area_conocimiento}",
        headers=auth_headers
    )

    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert len(data["items"]) > 0

    # Check if all items have the correct area
    for item in data["items"]:
        assert item["area_conocimiento"] == test_plantilla.area_conocimiento


@pytest.mark.asyncio
async def test_get_plantillas_by_grado(async_client: AsyncClient, auth_headers, test_plantilla):
    """Test getting templates by grade level"""
    response = await async_client.get(
        f"/api/v1/plantillas/by-grado/{test_plantilla.grado}",
        headers=auth_headers
    )

    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert len(data["items"]) > 0

    # Check if all items have the correct grade
    for item in data["items"]:
        assert item["grado"] == test_plantilla.grado


@pytest.mark.asyncio
async def test_get_plantillas_by_etiquetas(async_client: AsyncClient, auth_headers, test_plantilla):
    """Test getting templates by tags"""
    tag = test_plantilla.etiquetas[0]
    response = await async_client.get(
        f"/api/v1/plantillas/by-etiquetas?etiquetas={tag}",
        headers=auth_headers
    )

    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert len(data["items"]) > 0

    # Check if test template is in the list
    template_ids = [item["id"] for item in data["items"]]
    assert str(test_plantilla.id) in template_ids


@pytest.mark.asyncio
async def test_create_plantilla_from_planificacion(
    async_client: AsyncClient, auth_headers, test_planificacion
):
    """Test creating a template from an owned lesson plan"""
    plantilla_data = {
        "nombre": "Plantilla desde Planificación",
        "descripcion": "Plantilla creada a partir de una planificación existente",
        "tipo": "general",
        "etiquetas": ["convertida", "planificación"],
        "incluir_adaptaciones": True
    }

    response = await async_client.post(
        f"/api/v1/plantillas/from-planificacion/{test_planificacion.id}",
        json=plantilla_data,
        headers=auth_headers
    )

    assert response.status_code == 201
    data = response.json()
    assert data["nombre"] == plantilla_data["nombre"]
    assert data["descripcion"] == plantilla_data["descripcion"]
    assert data["area_conocimiento"] == test_planificacion.area_conocimiento
    assert data["grado"] == test_planificacion.grado