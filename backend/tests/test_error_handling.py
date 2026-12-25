"""
Tests para el manejo centralizado de errores (B1).

Verifican:
1. Que el handler global de AppException está registrado en main.app.
2. Que cada subclase de AppException se traduce al status code correcto
   con formato JSON uniforme {"detail": ...}.
3. Que los endpoints reales devuelven 401/403/404/503 con dependencias
   y repositorios mockeados (sin MongoDB).
"""
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.exceptions import (
    AppException,
    UnauthorizedError,
    ForbiddenError,
    NotFoundError,
    AppValidationError,
    ConflictError,
    ServiceUnavailableError,
)
from main import app as main_app, app_exception_handler


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

class _FakeUser:
    """Usuario mínimo para los dependency overrides (el endpoint solo usa .id)."""

    def __init__(self, user_id: str):
        self.id = user_id


@pytest.fixture
def client() -> TestClient:
    """
    TestClient sobre la app real sin ejecutar el lifespan (sin MongoDB).

    Limpia los dependency overrides al finalizar para no contaminar
    otros tests de la sesión.
    """
    from app.core.dependencies import get_current_user

    test_client = TestClient(main_app)
    yield test_client
    main_app.dependency_overrides.pop(get_current_user, None)


def _build_mini_app() -> FastAPI:
    """Mini-app que registra el mismo handler global y una ruta por excepción."""
    mini = FastAPI()
    mini.add_exception_handler(AppException, app_exception_handler)

    @mini.get("/raise/app")
    async def raise_app():
        raise AppException("Error genérico")

    @mini.get("/raise/unauthorized")
    async def raise_unauthorized():
        raise UnauthorizedError("No autenticado")

    @mini.get("/raise/forbidden")
    async def raise_forbidden():
        raise ForbiddenError("Sin permisos")

    @mini.get("/raise/not-found")
    async def raise_not_found():
        raise NotFoundError("No encontrado")

    @mini.get("/raise/validation")
    async def raise_validation():
        raise AppValidationError("Datos inválidos")

    @mini.get("/raise/conflict")
    async def raise_conflict():
        raise ConflictError("Conflicto")

    @mini.get("/raise/unavailable")
    async def raise_unavailable():
        raise ServiceUnavailableError("Servicio no disponible")

    @mini.get("/raise/custom-status")
    async def raise_custom_status():
        raise AppException("Status personalizado", status_code=418)

    return mini


# ---------------------------------------------------------------------------
# 1. Registro del handler global en la app real
# ---------------------------------------------------------------------------

def test_global_handler_registered_on_main_app():
    """El handler de AppException debe estar registrado en main.app."""
    assert AppException in main_app.exception_handlers


# ---------------------------------------------------------------------------
# 2. Contrato del handler (mini-app): status code + formato {"detail": ...}
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "path,expected_status,expected_detail",
    [
        ("/raise/app", 500, "Error genérico"),
        ("/raise/unauthorized", 401, "No autenticado"),
        ("/raise/forbidden", 403, "Sin permisos"),
        ("/raise/not-found", 404, "No encontrado"),
        ("/raise/validation", 400, "Datos inválidos"),
        ("/raise/conflict", 409, "Conflicto"),
        ("/raise/unavailable", 503, "Servicio no disponible"),
        ("/raise/custom-status", 418, "Status personalizado"),
    ],
)
def test_handler_returns_uniform_json(path, expected_status, expected_detail):
    mini_client = TestClient(_build_mini_app())
    response = mini_client.get(path)

    assert response.status_code == expected_status
    body = response.json()
    # Formato uniforme idéntico al de HTTPException de FastAPI
    assert body == {"detail": expected_detail}


# ---------------------------------------------------------------------------
# 3. Endpoints reales con dependencias mockeadas (sin MongoDB)
# ---------------------------------------------------------------------------

def test_get_missing_planificacion_returns_404(client, monkeypatch):
    """GET /planificaciones/{id} inexistente -> 404 con detail legible."""
    from app.core.dependencies import get_current_user
    from app.repositories.planificacion_repository import planificacion_repository

    async def fake_get_by_id(planificacion_id):
        return None

    monkeypatch.setattr(planificacion_repository, "get_planificacion_by_id", fake_get_by_id)
    main_app.dependency_overrides[get_current_user] = lambda: _FakeUser("docente-1")

    response = client.get("/api/v1/planificaciones/id-no-existente")

    assert response.status_code == 404
    assert response.json() == {"detail": "Lesson plan not found"}


def test_get_foreign_planificacion_returns_403(client, monkeypatch):
    """GET de una planificación de otro docente -> 403."""
    from app.core.dependencies import get_current_user
    from app.models.lesson_plan import Planificacion
    from app.repositories.planificacion_repository import planificacion_repository

    planificacion_ajena = Planificacion(
        titulo="Planificación ajena",
        area_conocimiento="Matemáticas",
        grado="3°",
        duracion_minutos=60,
        objetivo_general="Objetivo general de prueba para el test de permisos",
        objetivos_especificos=["Objetivo específico de prueba"],
        docente_id="otro-docente",
    )

    async def fake_get_by_id(planificacion_id):
        return planificacion_ajena

    monkeypatch.setattr(planificacion_repository, "get_planificacion_by_id", fake_get_by_id)
    main_app.dependency_overrides[get_current_user] = lambda: _FakeUser("docente-1")

    response = client.get("/api/v1/planificaciones/planificacion-ajena-id")

    assert response.status_code == 403
    assert response.json() == {"detail": "Not authorized to access this lesson plan"}


def test_login_with_unknown_user_returns_401(client, monkeypatch):
    """POST /auth/login con usuario inexistente -> 401 sin filtrar detalles."""
    from app.repositories.user_repository import user_repository

    async def fake_get_user(username_or_email):
        return None

    monkeypatch.setattr(user_repository, "get_user_by_username_or_email", fake_get_user)

    response = client.post(
        "/api/v1/auth/login",
        json={"username_or_email": "noexiste@example.com", "password": "cualquiera"},
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid credentials"}


def test_ai_endpoint_failure_returns_503_without_leaking_details(client, monkeypatch):
    """
    Si el proveedor de IA falla, el endpoint devuelve 503 con un mensaje
    claro y NO expone el error interno (ni traceback ni detalles del
    proveedor).
    """
    from app.core.dependencies import get_current_user
    from app.services.ai.factory import AIServiceFactory

    async def failing_get_service(provider):
        raise RuntimeError("fallo interno del proveedor: clave API inválida")

    monkeypatch.setattr(AIServiceFactory, "get_service", failing_get_service)
    main_app.dependency_overrides[get_current_user] = lambda: _FakeUser("docente-1")

    response = client.post(
        "/api/v1/ai/suggest-activities",
        json={
            "context": {
                "area_conocimiento": "Matemáticas",
                "grado": "5°",
                "objetivo": "Objetivo de prueba",
                "tipo_momento": "inicio",
                "duracion_minutos": 20,
            },
            "provider": "openai",
        },
    )

    assert response.status_code == 503
    body = response.json()
    assert body == {
        "detail": "El servicio de IA no está disponible en este momento. Inténtelo de nuevo más tarde."
    }
    # El detalle interno no debe filtrarse al cliente
    assert "fallo interno" not in response.text
    assert "RuntimeError" not in response.text
