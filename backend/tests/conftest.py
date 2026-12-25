"""
Configuración de tests: TODA la suite corre con mongomock-motor,
sin necesidad de un MongoDB real ni de Docker.

El parche se aplica aquí, antes de que ningún test use la base de datos:
`app.core.database.connect_to_mongo` resuelve `AsyncIOMotorClient` desde
los globales del módulo en cada llamada, así que basta con sustituir ese
nombre por el cliente mock de mongomock para que cualquier conexión
(acelere la app o la creen los repositorios) quede en memoria.

Cada test recibe una base de datos fresca (`test_db`), lo que garantiza
aislamiento total sin necesidad de limpieza entre tests.
"""
from typing import AsyncGenerator

import pytest
import pytest_asyncio
import mongomock_motor

# --- Parche del cliente MongoDB (debe ir ANTES de usar la app/BD) --------
from app.core import database as database_module
from app.core.config import settings
from app.core.database import db
from main import app

database_module.AsyncIOMotorClient = mongomock_motor.AsyncMongoMockClient

from fastapi.testclient import TestClient  # noqa: E402


@pytest_asyncio.fixture
async def test_db() -> AsyncGenerator:
    """
    Base de datos mongomock fresca por test (aislamiento total: cada test
    empieza con una instancia nueva en memoria, sin datos residuales).
    """
    client = mongomock_motor.AsyncMongoMockClient()
    database = client[f"{settings.DATABASE_NAME}_test"]
    yield database


@pytest_asyncio.fixture
async def clean_db(test_db):
    """
    Inyecta la base de datos de test en la app (los repositorios la
    obtienen vía `get_database()`) y restaura la conexión original al
    finalizar el test.
    """
    original_database = db.database
    db.database = test_db
    yield test_db
    db.database = original_database


@pytest.fixture
def client() -> TestClient:
    """
    Cliente síncrono sobre la app real SIN ejecutar el lifespan (no crea
    conexión a Mongo). Para tests que tocan la BD, combinar con `clean_db`.
    """
    return TestClient(app)


@pytest.fixture
def client_with_db() -> TestClient:
    """
    TestClient síncrono con una base de datos mongomock fresca inyectada.

    Equivalente síncrono a `async_client` + `clean_db`, para tests que
    usan TestClient (los tests síncronos no pueden consumir fixtures
    pytest-asyncio en modo estricto).
    """
    original_database = db.database
    mock_client = mongomock_motor.AsyncMongoMockClient()
    db.database = mock_client[f"{settings.DATABASE_NAME}_test"]
    try:
        yield TestClient(app)
    finally:
        db.database = original_database


@pytest_asyncio.fixture
async def async_client(clean_db):
    """
    Cliente asíncrono sobre el transport ASGI de la app.

    Usa `httpx.ASGITransport` (el parámetro `app=` de AsyncClient está
    obsoleto desde httpx 0.23 y fue eliminado en versiones posteriores).
    """
    from httpx import ASGITransport, AsyncClient

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture
async def test_user(async_client):
    """
    Registra un usuario de prueba y devuelve `(user_dict, auth_headers)`.

    `user_dict` es el UserResponse del registro (incluye `id`), y
    `auth_headers` contiene el `Authorization: Bearer <access_token>`
    obtenido tras iniciar sesión con las mismas credenciales.
    """
    user_data = {
        "username": "testteacher",
        "email": "teacher@test.com",
        "password": "TestPassword123",
        "full_name": "Test Teacher",
    }
    response = await async_client.post("/api/v1/auth/register", json=user_data)
    assert response.status_code == 201

    login_response = await async_client.post(
        "/api/v1/auth/login",
        json={"username_or_email": "teacher@test.com", "password": "TestPassword123"},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    return response.json(), {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def auth_headers(test_user):
    """Cabeceras de autorización de un usuario autenticado de prueba."""
    return test_user[1]
