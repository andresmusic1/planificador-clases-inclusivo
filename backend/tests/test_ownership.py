"""
Tests de propiedad de recursos (B2).

Verifican que las reglas de propiedad se aplican en la capa de API:

- **Planificaciones** (propiedad por ``docente_id``): solo el docente dueño
  puede leer, actualizar, eliminar y duplicar; el listado y las estadísticas
  se acotan al usuario actual.
- **Plantillas** (propiedad por ``creador_id``): la lectura es pública por
  diseño (biblioteca compartida de plantillas), pero solo el creador puede
  actualizar/eliminar, y no se puede crear una plantilla a partir de una
  planificación ajena.
- **Validación de cumplimiento**: todos los endpoints requieren propiedad de
  la planificación sobre la que operan.

No requieren MongoDB: los repositorios se sustituyen con monkeypatch y la
dependencia ``get_current_user`` se anula con dependency_overrides (mismo
patrón que ``test_error_handling.py``). En los casos de escritura ajena se
instala además un fake que revienta si llega a ejecutarse, para demostrar
que la verificación de propiedad ocurre ANTES de cualquier mutación.
"""
import pytest
from fastapi.testclient import TestClient

from app.core.dependencies import get_current_user
from app.models.enums import TipoPlantilla
from app.models.lesson_plan import Planificacion
from app.models.template import Plantilla
from app.repositories.planificacion_repository import planificacion_repository
from app.repositories.plantilla_repository import plantilla_repository
from main import app as main_app

DOCENTE_ACTUAL = "111111111111111111111111"
OTRO_DOCENTE = "222222222222222222222222"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

class _FakeUser:
    """Usuario mínimo para la dependencia override (el endpoint solo usa .id)."""

    def __init__(self, user_id: str):
        self.id = user_id


def _login_as(user_id: str):
    """Anula get_current_user para que todos los endpoints vean a `user_id`."""
    main_app.dependency_overrides[get_current_user] = lambda: _FakeUser(user_id)


def _planificacion(docente_id: str, titulo: str = "Plan de prueba") -> Planificacion:
    """Planificación válida mínima, propiedad de `docente_id`."""
    return Planificacion(
        titulo=titulo,
        area_conocimiento="Matemáticas",
        grado="3°",
        duracion_minutos=60,
        objetivo_general="Objetivo general lo bastante largo para validar el modelo",
        objetivos_especificos=["Objetivo específico de prueba"],
        docente_id=docente_id,
    )


def _plantilla(creador_id: str, nombre: str = "Plantilla de prueba") -> Plantilla:
    """Plantilla válida mínima, creada por `creador_id`."""
    return Plantilla(
        nombre=nombre,
        descripcion="Descripción lo bastante larga para validar el modelo",
        area_conocimiento="Matemáticas",
        grado="3°",
        tipo=TipoPlantilla.GENERAL,
        creador_id=creador_id,
    )


def _mutacion_prohibida(nombre_metodo: str):
    """Fake que convierte cualquier llamada de mutación en un fallo del test."""

    async def _fake(*args, **kwargs):
        raise AssertionError(
            f"{nombre_metodo} no debe ejecutarse sobre un recurso ajeno"
        )

    return _fake


@pytest.fixture
def client() -> TestClient:
    """
    TestClient sobre la app real sin ejecutar el lifespan (sin MongoDB).

    Limpia los dependency overrides al finalizar para no contaminar
    otros tests de la sesión.
    """
    test_client = TestClient(main_app)
    yield test_client
    main_app.dependency_overrides.pop(get_current_user, None)


# ---------------------------------------------------------------------------
# Planificaciones — propiedad por docente_id
# ---------------------------------------------------------------------------

class TestPlanificacionesOwnership:

    def test_get_foreign_planificacion_returns_403(self, client, monkeypatch):
        """Un docente no puede leer la planificación de otro."""
        ajena = _planificacion(OTRO_DOCENTE)

        async def fake_get_by_id(planificacion_id):
            return ajena

        monkeypatch.setattr(
            planificacion_repository, "get_planificacion_by_id", fake_get_by_id
        )
        _login_as(DOCENTE_ACTUAL)

        response = client.get(f"/api/v1/planificaciones/{ajena.id}")

        assert response.status_code == 403
        assert response.json() == {
            "detail": "Not authorized to access this lesson plan"
        }

    def test_update_foreign_planificacion_returns_403(self, client, monkeypatch):
        """Un docente no puede actualizar la planificación de otro."""
        ajena = _planificacion(OTRO_DOCENTE)

        async def fake_get_by_id(planificacion_id):
            return ajena

        monkeypatch.setattr(
            planificacion_repository, "get_planificacion_by_id", fake_get_by_id
        )
        monkeypatch.setattr(
            planificacion_repository,
            "update_planificacion",
            _mutacion_prohibida("update_planificacion"),
        )
        _login_as(DOCENTE_ACTUAL)

        response = client.put(
            f"/api/v1/planificaciones/{ajena.id}",
            json={"titulo": "Título modificado por un tercero"},
        )

        assert response.status_code == 403
        assert response.json() == {
            "detail": "Not authorized to update this lesson plan"
        }

    def test_delete_foreign_planificacion_returns_403(self, client, monkeypatch):
        """Un docente no puede eliminar la planificación de otro."""
        ajena = _planificacion(OTRO_DOCENTE)

        async def fake_get_by_id(planificacion_id):
            return ajena

        monkeypatch.setattr(
            planificacion_repository, "get_planificacion_by_id", fake_get_by_id
        )
        monkeypatch.setattr(
            planificacion_repository,
            "delete_planificacion",
            _mutacion_prohibida("delete_planificacion"),
        )
        _login_as(DOCENTE_ACTUAL)

        response = client.delete(f"/api/v1/planificaciones/{ajena.id}")

        assert response.status_code == 403
        assert response.json() == {
            "detail": "Not authorized to delete this lesson plan"
        }

    def test_duplicate_foreign_planificacion_returns_403(self, client, monkeypatch):
        """Un docente no puede duplicar la planificación de otro."""
        ajena = _planificacion(OTRO_DOCENTE)

        async def fake_get_by_id(planificacion_id):
            return ajena

        monkeypatch.setattr(
            planificacion_repository, "get_planificacion_by_id", fake_get_by_id
        )
        monkeypatch.setattr(
            planificacion_repository,
            "duplicate_planificacion",
            _mutacion_prohibida("duplicate_planificacion"),
        )
        _login_as(DOCENTE_ACTUAL)

        response = client.post(
            f"/api/v1/planificaciones/{ajena.id}/duplicate", json={}
        )

        assert response.status_code == 403
        assert response.json() == {
            "detail": "Not authorized to duplicate this lesson plan"
        }

    def test_list_is_scoped_to_current_user(self, client, monkeypatch):
        """El listado solo consulta las planificaciones del usuario actual."""
        capturado = {}

        async def fake_get_planificaciones(**kwargs):
            capturado.update(kwargs)
            return [_planificacion(DOCENTE_ACTUAL)], 1

        monkeypatch.setattr(
            planificacion_repository, "get_planificaciones", fake_get_planificaciones
        )
        _login_as(DOCENTE_ACTUAL)

        response = client.get("/api/v1/planificaciones/")

        assert response.status_code == 200
        assert capturado["docente_id"] == DOCENTE_ACTUAL
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["docente_id"] == DOCENTE_ACTUAL

    def test_stats_are_scoped_to_current_user(self, client, monkeypatch):
        """Las estadísticas solo cuentan las planificaciones del usuario actual."""
        capturado = {}

        async def fake_get_stats(docente_id):
            capturado["docente_id"] = docente_id
            return {
                "total": 2,
                "borrador": 2,
                "en_revision": 0,
                "aprobada": 0,
                "archivada": 0,
            }

        monkeypatch.setattr(
            planificacion_repository,
            "get_planificaciones_stats",
            fake_get_stats,
        )
        _login_as(DOCENTE_ACTUAL)

        response = client.get("/api/v1/planificaciones/stats")

        assert response.status_code == 200
        assert capturado["docente_id"] == DOCENTE_ACTUAL
        assert response.json()["total"] == 2

    def test_owner_can_read_own_planificacion(self, client, monkeypatch):
        """Control positivo: el dueño puede leer su propia planificación."""
        propia = _planificacion(DOCENTE_ACTUAL)

        async def fake_get_by_id(planificacion_id):
            return propia

        monkeypatch.setattr(
            planificacion_repository, "get_planificacion_by_id", fake_get_by_id
        )
        _login_as(DOCENTE_ACTUAL)

        response = client.get(f"/api/v1/planificaciones/{propia.id}")

        assert response.status_code == 200
        data = response.json()
        # A3: la respuesta usa la clave "id" (response_model_by_alias=False)
        assert data["id"] == str(propia.id)
        assert "_id" not in data
        assert data["docente_id"] == DOCENTE_ACTUAL

    def test_owner_can_update_own_planificacion(self, client, monkeypatch):
        """Control positivo: el dueño puede actualizar su planificación."""
        propia = _planificacion(DOCENTE_ACTUAL)

        async def fake_get_by_id(planificacion_id):
            return propia

        async def fake_update(planificacion_id, planificacion):
            return planificacion

        monkeypatch.setattr(
            planificacion_repository, "get_planificacion_by_id", fake_get_by_id
        )
        monkeypatch.setattr(
            planificacion_repository, "update_planificacion", fake_update
        )
        _login_as(DOCENTE_ACTUAL)

        response = client.put(
            f"/api/v1/planificaciones/{propia.id}",
            json={"titulo": "Título actualizado por el dueño"},
        )

        assert response.status_code == 200
        assert response.json()["titulo"] == "Título actualizado por el dueño"

    def test_owner_can_delete_own_planificacion(self, client, monkeypatch):
        """Control positivo: el dueño puede eliminar su planificación."""
        propia = _planificacion(DOCENTE_ACTUAL)

        async def fake_get_by_id(planificacion_id):
            return propia

        async def fake_delete(planificacion_id):
            return True

        monkeypatch.setattr(
            planificacion_repository, "get_planificacion_by_id", fake_get_by_id
        )
        monkeypatch.setattr(
            planificacion_repository, "delete_planificacion", fake_delete
        )
        _login_as(DOCENTE_ACTUAL)

        response = client.delete(f"/api/v1/planificaciones/{propia.id}")

        assert response.status_code == 204

    def test_owner_can_duplicate_own_planificacion(self, client, monkeypatch):
        """Control positivo: el dueño puede duplicar su planificación."""
        propia = _planificacion(DOCENTE_ACTUAL)
        copia = _planificacion(DOCENTE_ACTUAL, titulo="Copia de la propia")
        capturado = {}

        async def fake_get_by_id(planificacion_id):
            return propia

        async def fake_duplicate(**kwargs):
            capturado.update(kwargs)
            return copia

        monkeypatch.setattr(
            planificacion_repository, "get_planificacion_by_id", fake_get_by_id
        )
        monkeypatch.setattr(
            planificacion_repository, "duplicate_planificacion", fake_duplicate
        )
        _login_as(DOCENTE_ACTUAL)

        response = client.post(
            f"/api/v1/planificaciones/{propia.id}/duplicate",
            json={"nuevo_titulo": "Copia de la propia"},
        )

        assert response.status_code == 200
        assert capturado["new_docente_id"] == DOCENTE_ACTUAL
        assert response.json()["id"] == str(copia.id)


# ---------------------------------------------------------------------------
# Plantillas — propiedad por creador_id (lectura pública, escritura privada)
# ---------------------------------------------------------------------------

class TestPlantillasOwnership:

    def test_update_foreign_plantilla_returns_403(self, client, monkeypatch):
        """Solo el creador puede actualizar una plantilla."""
        ajena = _plantilla(OTRO_DOCENTE)

        async def fake_get_by_id(plantilla_id):
            return ajena

        monkeypatch.setattr(plantilla_repository, "get_plantilla_by_id", fake_get_by_id)
        monkeypatch.setattr(
            plantilla_repository,
            "update_plantilla",
            _mutacion_prohibida("update_plantilla"),
        )
        _login_as(DOCENTE_ACTUAL)

        response = client.put(
            f"/api/v1/plantillas/{ajena.id}",
            json={"nombre": "Nombre modificado por un tercero"},
        )

        assert response.status_code == 403
        assert response.json() == {
            "detail": "Not authorized to update this template"
        }

    def test_delete_foreign_plantilla_returns_403(self, client, monkeypatch):
        """Solo el creador puede eliminar una plantilla."""
        ajena = _plantilla(OTRO_DOCENTE)

        async def fake_get_by_id(plantilla_id):
            return ajena

        monkeypatch.setattr(plantilla_repository, "get_plantilla_by_id", fake_get_by_id)
        monkeypatch.setattr(
            plantilla_repository,
            "delete_plantilla",
            _mutacion_prohibida("delete_plantilla"),
        )
        _login_as(DOCENTE_ACTUAL)

        response = client.delete(f"/api/v1/plantillas/{ajena.id}")

        assert response.status_code == 403
        assert response.json() == {
            "detail": "Not authorized to delete this template"
        }

    def test_from_foreign_planificacion_returns_403(self, client, monkeypatch):
        """No se puede crear una plantilla a partir de una planificación ajena."""
        ajena = _planificacion(OTRO_DOCENTE)

        async def fake_get_by_id(planificacion_id):
            return ajena

        monkeypatch.setattr(
            planificacion_repository, "get_planificacion_by_id", fake_get_by_id
        )
        monkeypatch.setattr(
            plantilla_repository,
            "create_from_planificacion",
            _mutacion_prohibida("create_from_planificacion"),
        )
        _login_as(DOCENTE_ACTUAL)

        response = client.post(
            f"/api/v1/plantillas/from-planificacion/{ajena.id}",
            json={
                "nombre": "Plantilla a partir de plan ajena",
                "descripcion": "Descripción lo bastante larga para validar",
                "tipo": "general",
            },
        )

        assert response.status_code == 403
        assert response.json() == {
            "detail": "Not authorized to create template from this lesson plan"
        }

    def test_read_plantilla_is_shared(self, client, monkeypatch):
        """
        La lectura de plantillas es pública por diseño: cualquier usuario
        autenticado puede ver cualquier plantilla (biblioteca compartida).
        """
        ajena = _plantilla(OTRO_DOCENTE)

        async def fake_get_by_id(plantilla_id):
            return ajena

        async def fake_increment_popularity(plantilla_id):
            return None

        monkeypatch.setattr(plantilla_repository, "get_plantilla_by_id", fake_get_by_id)
        monkeypatch.setattr(
            plantilla_repository, "increment_popularity", fake_increment_popularity
        )
        _login_as(DOCENTE_ACTUAL)

        response = client.get(f"/api/v1/plantillas/{ajena.id}")

        assert response.status_code == 200
        assert response.json()["creador_id"] == OTRO_DOCENTE

    def test_owner_can_update_own_plantilla(self, client, monkeypatch):
        """Control positivo: el creador puede actualizar su plantilla."""
        propia = _plantilla(DOCENTE_ACTUAL)

        async def fake_get_by_id(plantilla_id):
            return propia

        async def fake_update(plantilla_id, plantilla):
            return plantilla

        monkeypatch.setattr(plantilla_repository, "get_plantilla_by_id", fake_get_by_id)
        monkeypatch.setattr(plantilla_repository, "update_plantilla", fake_update)
        _login_as(DOCENTE_ACTUAL)

        response = client.put(
            f"/api/v1/plantillas/{propia.id}",
            json={"nombre": "Nombre actualizado por el creador"},
        )

        assert response.status_code == 200
        assert response.json()["nombre"] == "Nombre actualizado por el creador"


# ---------------------------------------------------------------------------
# Validación de cumplimiento — propiedad vía planificación
# ---------------------------------------------------------------------------

class TestValidationOwnership:
    """
    Los 6 endpoints de cumplimiento rechazan planificaciones ajenas con 403.

    El módulo app.api.validation usa su propia instancia de repositorio
    (``planificacion_repo``), por lo que el fake se instala sobre ella.
    """

    @pytest.mark.parametrize(
        "method,path,json_body",
        [
            ("post", "/api/v1/validation/validate", {"planificacion_id": "plan-ajeno"}),
            ("get", "/api/v1/validation/report/plan-ajeno", None),
            (
                "post",
                "/api/v1/validation/udl-compliance?planificacion_id=plan-ajeno",
                None,
            ),
            (
                "post",
                "/api/v1/validation/decree-1421-compliance?planificacion_id=plan-ajeno",
                None,
            ),
            (
                "post",
                "/api/v1/validation/educational-standards-compliance"
                "?planificacion_id=plan-ajeno",
                None,
            ),
            ("get", "/api/v1/validation/visual-indicators/plan-ajeno", None),
        ],
    )
    def test_rejects_foreign_planificacion(
        self, client, monkeypatch, method, path, json_body
    ):
        import app.api.validation as validation_module

        ajena = _planificacion(OTRO_DOCENTE)

        async def fake_get_by_id(planificacion_id):
            return ajena

        monkeypatch.setattr(
            validation_module.planificacion_repo,
            "get_planificacion_by_id",
            fake_get_by_id,
        )
        _login_as(DOCENTE_ACTUAL)

        request = getattr(client, method)
        if json_body is None:
            response = request(path)
        else:
            response = request(path, json=json_body)

        assert response.status_code == 403
        assert response.json() == {"detail": "Access denied to this lesson plan"}