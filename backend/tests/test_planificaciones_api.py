"""
Integration tests for the lesson plans API (end-to-end over ASGI transport
with a mongomock-backed database, see conftest.py).
"""
import pytest
import pytest_asyncio
from httpx import AsyncClient
from fastapi import status


class TestPlanificacionesAPI:
    """Integration tests for lesson plans API endpoints"""

    @pytest_asyncio.fixture
    async def test_user_token(self, async_client):
        """Create a test user and return auth token"""
        user_data = {
            "username": "testteacher",
            "email": "teacher@test.com",
            "password": "TestPassword123",
            "full_name": "Test Teacher"
        }

        # Register user
        response = await async_client.post("/api/v1/auth/register", json=user_data)
        assert response.status_code == status.HTTP_201_CREATED

        # Login to get token (JSON body: username_or_email + password)
        login_data = {
            "username_or_email": "testteacher",
            "password": "TestPassword123"
        }
        response = await async_client.post("/api/v1/auth/login", json=login_data)
        assert response.status_code == status.HTTP_200_OK

        token_data = response.json()
        return token_data["access_token"]

    @pytest_asyncio.fixture
    async def auth_headers(self, test_user_token):
        """Create authorization headers"""
        return {"Authorization": f"Bearer {test_user_token}"}

    @pytest.fixture
    def sample_planificacion_data(self):
        """Sample lesson plan data for testing"""
        return {
            "titulo": "Introducción a las figuras geométricas",
            "area_conocimiento": "Matemáticas",
            "grado": "3°",
            "duracion_minutos": 90,
            "objetivo_general": "Los estudiantes identificarán y clasificarán figuras geométricas básicas",
            "objetivos_especificos": [
                "Reconocer triángulos, cuadrados y círculos",
                "Clasificar figuras por sus características principales"
            ]
        }

    @pytest.mark.asyncio
    async def test_create_planificacion_success(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        sample_planificacion_data: dict
    ):
        """Test successful lesson plan creation"""
        response = await async_client.post(
            "/api/v1/planificaciones/",
            json=sample_planificacion_data,
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()

        assert data["titulo"] == sample_planificacion_data["titulo"]
        assert data["area_conocimiento"] == sample_planificacion_data["area_conocimiento"]
        assert data["grado"] == sample_planificacion_data["grado"]
        assert data["duracion_minutos"] == sample_planificacion_data["duracion_minutos"]
        assert data["objetivo_general"] == sample_planificacion_data["objetivo_general"]
        assert data["objetivos_especificos"] == sample_planificacion_data["objetivos_especificos"]
        assert data["estado"] == "borrador"
        assert "id" in data
        assert "docente_id" in data
        assert "fecha_creacion" in data
        assert "fecha_modificacion" in data

    @pytest.mark.asyncio
    async def test_create_planificacion_validation_errors(
        self,
        async_client: AsyncClient,
        auth_headers: dict
    ):
        """Test lesson plan creation with validation errors"""
        # titulo < 5 chars, duracion < 30 min, objetivo < 20 chars
        invalid_data = {
            "titulo": "Test",
            "area_conocimiento": "Matemáticas",
            "grado": "3°",
            "duracion_minutos": 20,
            "objetivo_general": "Short"
        }

        response = await async_client.post(
            "/api/v1/planificaciones/",
            json=invalid_data,
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    @pytest.mark.asyncio
    async def test_create_planificacion_unauthorized(
        self,
        async_client: AsyncClient,
        sample_planificacion_data: dict
    ):
        """Test lesson plan creation without authentication"""
        response = await async_client.post(
            "/api/v1/planificaciones/",
            json=sample_planificacion_data
        )

        # HTTPBearer (auto_error=True) responde 403 cuando falta la cabecera
        # Authorization; el 401 queda reservado para tokens inválidos/expirados.
        assert response.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.asyncio
    async def test_get_planificaciones_empty(
        self,
        async_client: AsyncClient,
        auth_headers: dict
    ):
        """Test getting lesson plans when none exist"""
        response = await async_client.get(
            "/api/v1/planificaciones/",
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert data["items"] == []
        assert data["total"] == 0
        assert data["page"] == 1
        assert data["size"] == 20
        assert data["pages"] == 0

    @pytest.mark.asyncio
    async def test_get_planificaciones_with_data(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        sample_planificacion_data: dict
    ):
        """Test getting lesson plans with existing data"""
        create_response = await async_client.post(
            "/api/v1/planificaciones/",
            json=sample_planificacion_data,
            headers=auth_headers
        )
        assert create_response.status_code == status.HTTP_201_CREATED

        response = await async_client.get(
            "/api/v1/planificaciones/",
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert len(data["items"]) == 1
        assert data["total"] == 1
        assert data["page"] == 1
        assert data["size"] == 20
        assert data["pages"] == 1
        assert data["items"][0]["titulo"] == sample_planificacion_data["titulo"]
    @pytest.mark.asyncio
    async def test_get_planificaciones_pagination(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        sample_planificacion_data: dict
    ):
        """Test lesson plans pagination"""
        for i in range(5):
            plan_data = sample_planificacion_data.copy()
            plan_data["titulo"] = f"Plan número {i+1}"

            response = await async_client.post(
                "/api/v1/planificaciones/",
                json=plan_data,
                headers=auth_headers
            )
            assert response.status_code == status.HTTP_201_CREATED

        response = await async_client.get(
            "/api/v1/planificaciones/?page=1&size=3",
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert len(data["items"]) == 3
        assert data["total"] == 5
        assert data["page"] == 1
        assert data["size"] == 3
        assert data["pages"] == 2

    @pytest.mark.asyncio
    async def test_get_planificaciones_filtering(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        sample_planificacion_data: dict
    ):
        """Test lesson plans filtering by subject area"""
        math_plan = sample_planificacion_data.copy()
        math_plan["area_conocimiento"] = "Matemáticas"

        science_plan = sample_planificacion_data.copy()
        science_plan["titulo"] = "Introducción a la física"
        science_plan["area_conocimiento"] = "Ciencias"

        await async_client.post("/api/v1/planificaciones/", json=math_plan, headers=auth_headers)
        await async_client.post("/api/v1/planificaciones/", json=science_plan, headers=auth_headers)

        response = await async_client.get(
            "/api/v1/planificaciones/?area_conocimiento=Matemáticas",
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert len(data["items"]) == 1
        assert data["items"][0]["area_conocimiento"] == "Matemáticas"

    @pytest.mark.asyncio
    async def test_get_planificaciones_search(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        sample_planificacion_data: dict
    ):
        """Test lesson plans search functionality"""
        response = await async_client.post(
            "/api/v1/planificaciones/",
            json=sample_planificacion_data,
            headers=auth_headers
        )
        assert response.status_code == status.HTTP_201_CREATED

        response = await async_client.get(
            "/api/v1/planificaciones/?search=geométricas",
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert len(data["items"]) == 1
        assert "geométricas" in data["items"][0]["titulo"]

    @pytest.mark.asyncio
    async def test_get_planificacion_by_id_success(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        sample_planificacion_data: dict
    ):
        """Test getting a specific lesson plan by ID"""
        create_response = await async_client.post(
            "/api/v1/planificaciones/",
            json=sample_planificacion_data,
            headers=auth_headers
        )
        assert create_response.status_code == status.HTTP_201_CREATED
        created_plan = create_response.json()

        response = await async_client.get(
            f"/api/v1/planificaciones/{created_plan['id']}",
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert data["titulo"] == sample_planificacion_data["titulo"]
        assert data["id"] == created_plan["id"]

    @pytest.mark.asyncio
    async def test_get_planificacion_by_id_not_found(
        self,
        async_client: AsyncClient,
        auth_headers: dict
    ):
        """Test getting non-existent lesson plan"""
        response = await async_client.get(
            "/api/v1/planificaciones/507f1f77bcf86cd799439011",
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_update_planificacion_success(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        sample_planificacion_data: dict
    ):
        """Test successful partial lesson plan update"""
        create_response = await async_client.post(
            "/api/v1/planificaciones/",
            json=sample_planificacion_data,
            headers=auth_headers
        )
        assert create_response.status_code == status.HTTP_201_CREATED
        created_plan = create_response.json()

        update_data = {
            "titulo": "Título actualizado",
            "duracion_minutos": 120
        }

        response = await async_client.put(
            f"/api/v1/planificaciones/{created_plan['id']}",
            json=update_data,
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert data["titulo"] == update_data["titulo"]
        assert data["duracion_minutos"] == update_data["duracion_minutos"]
        assert data["area_conocimiento"] == sample_planificacion_data["area_conocimiento"]  # Unchanged

    @pytest.mark.asyncio
    async def test_update_planificacion_not_found(
        self,
        async_client: AsyncClient,
        auth_headers: dict
    ):
        """Test updating non-existent lesson plan"""
        update_data = {"titulo": "Nuevo título"}

        response = await async_client.put(
            "/api/v1/planificaciones/507f1f77bcf86cd799439011",
            json=update_data,
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
    @pytest.mark.asyncio
    async def test_delete_planificacion_success(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        sample_planificacion_data: dict
    ):
        """Test successful lesson plan deletion"""
        create_response = await async_client.post(
            "/api/v1/planificaciones/",
            json=sample_planificacion_data,
            headers=auth_headers
        )
        assert create_response.status_code == status.HTTP_201_CREATED
        created_plan = create_response.json()

        response = await async_client.delete(
            f"/api/v1/planificaciones/{created_plan['id']}",
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_204_NO_CONTENT

        # Verify deletion
        get_response = await async_client.get(
            f"/api/v1/planificaciones/{created_plan['id']}",
            headers=auth_headers
        )
        assert get_response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_delete_planificacion_not_found(
        self,
        async_client: AsyncClient,
        auth_headers: dict
    ):
        """Test deleting non-existent lesson plan"""
        response = await async_client.delete(
            "/api/v1/planificaciones/507f1f77bcf86cd799439011",
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_duplicate_planificacion_success(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        sample_planificacion_data: dict
    ):
        """Test successful lesson plan duplication"""
        create_response = await async_client.post(
            "/api/v1/planificaciones/",
            json=sample_planificacion_data,
            headers=auth_headers
        )
        assert create_response.status_code == status.HTTP_201_CREATED
        created_plan = create_response.json()

        duplicate_data = {"nuevo_titulo": "Copia personalizada"}

        response = await async_client.post(
            f"/api/v1/planificaciones/{created_plan['id']}/duplicate",
            json=duplicate_data,
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert data["titulo"] == duplicate_data["nuevo_titulo"]
        assert data["area_conocimiento"] == sample_planificacion_data["area_conocimiento"]
        assert data["estado"] == "borrador"
        assert data["id"] != created_plan["id"]  # Different ID

    @pytest.mark.asyncio
    async def test_duplicate_planificacion_default_title(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        sample_planificacion_data: dict
    ):
        """Test lesson plan duplication with default title"""
        create_response = await async_client.post(
            "/api/v1/planificaciones/",
            json=sample_planificacion_data,
            headers=auth_headers
        )
        assert create_response.status_code == status.HTTP_201_CREATED
        created_plan = create_response.json()

        response = await async_client.post(
            f"/api/v1/planificaciones/{created_plan['id']}/duplicate",
            json={},
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert data["titulo"].startswith("Copia de ")
        assert sample_planificacion_data["titulo"] in data["titulo"]

    @pytest.mark.asyncio
    async def test_duplicate_planificacion_not_found(
        self,
        async_client: AsyncClient,
        auth_headers: dict
    ):
        """Test duplicating non-existent lesson plan"""
        response = await async_client.post(
            "/api/v1/planificaciones/507f1f77bcf86cd799439011/duplicate",
            json={},
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_get_planificaciones_stats(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        sample_planificacion_data: dict
    ):
        """Test getting lesson plan statistics"""
        plan1 = sample_planificacion_data.copy()
        plan1["titulo"] = "Plan uno"

        plan2 = sample_planificacion_data.copy()
        plan2["titulo"] = "Plan dos"

        await async_client.post("/api/v1/planificaciones/", json=plan1, headers=auth_headers)
        await async_client.post("/api/v1/planificaciones/", json=plan2, headers=auth_headers)

        response = await async_client.get(
            "/api/v1/planificaciones/stats",
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert data["total"] == 2
        assert data["borrador"] == 2  # Default state
        assert data["en_revision"] == 0
        assert data["aprobada"] == 0
        assert data["archivada"] == 0

    @pytest.mark.asyncio
    async def test_unauthorized_access_to_other_user_plan(
        self,
        async_client: AsyncClient,
        sample_planificacion_data: dict
    ):
        """Test that users cannot access other users' lesson plans"""
        user1_data = {
            "username": "teacher1",
            "email": "teacher1@test.com",
            "password": "TeacherPass123",
            "full_name": "Teacher One"
        }

        register_response = await async_client.post("/api/v1/auth/register", json=user1_data)
        assert register_response.status_code == status.HTTP_201_CREATED

        login_response = await async_client.post(
            "/api/v1/auth/login",
            json={"username_or_email": "teacher1", "password": "TeacherPass123"}
        )
        assert login_response.status_code == status.HTTP_200_OK
        user1_headers = {"Authorization": f"Bearer {login_response.json()['access_token']}"}

        # Create lesson plan as user1
        create_response = await async_client.post(
            "/api/v1/planificaciones/",
            json=sample_planificacion_data,
            headers=user1_headers
        )
        assert create_response.status_code == status.HTTP_201_CREATED
        created_plan = create_response.json()

        # Create second user
        user2_data = {
            "username": "teacher2",
            "email": "teacher2@test.com",
            "password": "TeacherPass123",
            "full_name": "Teacher Two"
        }

        register_response = await async_client.post("/api/v1/auth/register", json=user2_data)
        assert register_response.status_code == status.HTTP_201_CREATED

        login_response = await async_client.post(
            "/api/v1/auth/login",
            json={"username_or_email": "teacher2", "password": "TeacherPass123"}
        )
        assert login_response.status_code == status.HTTP_200_OK
        user2_headers = {"Authorization": f"Bearer {login_response.json()['access_token']}"}

        # Try to access user1's lesson plan as user2
        response = await async_client.get(
            f"/api/v1/planificaciones/{created_plan['id']}",
            headers=user2_headers
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN


class TestPlanificacionWizardAPI:
    """Integration tests for the planning wizard payload (7 steps)"""

    @pytest.fixture
    def sample_planificacion_data(self):
        """Payload básico (campos mínimos) para pruebas de actualización"""
        return {
            "titulo": "Introducción a las figuras geométricas",
            "area_conocimiento": "Matemáticas",
            "grado": "3°",
            "duracion_minutos": 90,
            "objetivo_general": "Los estudiantes identificarán y clasificarán figuras geométricas básicas",
            "objetivos_especificos": [
                "Reconocer triángulos, cuadrados y círculos",
                "Clasificar figuras por sus características principales"
            ]
        }

    @pytest.fixture
    def wizard_payload_completo(self):
        """Complete wizard payload: all steps filled, coherent durations"""
        return {
            "titulo": "Fracciones equivalentes con material concreto",
            "area_conocimiento": "Matemáticas",
            "grado": "5°",
            "duracion_minutos": 90,
            "objetivo_general": (
                "Los estudiantes comprenderán y representarán fracciones "
                "equivalentes usando material concreto y representaciones gráficas"
            ),
            "objetivos_especificos": [
                "Representar fracciones equivalentes con material concreto",
                "Identificar fracciones equivalentes en representaciones gráficas"
            ],
            "referentes_curriculares": [
                {
                    "tipo_referente": "dba",
                    "area": "Matemáticas",
                    "grado": "5°",
                    "codigo": "T.5.1",
                    "descripcion": (
                        "Se comunica y representa ideas matemáticas usando varios lenguajes"
                    )
                },
                {
                    "tipo_referente": "ebc",
                    "area": "Matemáticas",
                    "grado": "5°",
                    "descripcion": (
                        "Pensamiento numérico: propongo y resuelvo problemas de "
                        "proporcionalidad y fracciones"
                    )
                }
            ],
            "perfiles_estudiantes": [
                {
                    "tipo": "discapacidad_visual",
                    "categoria": "discapacidad",
                    "barreras": ["Acceso a material visual impreso"],
                    "ajustes_razonables": [
                        "Material en alto contraste",
                        "Descripción verbal del material"
                    ],
                    "tiene_piar": True
                },
                {
                    "tipo": "superdotado",
                    "categoria": "talento_excepcional",
                    "barreras": ["Falta de retos que estimen su ritmo"],
                    "ajustes_razonables": ["Retos de enriquecimiento"]
                }
            ],
            "momento_inicio": {
                "tipo": "inicio",
                "duracion_minutos": 15,
                "objetivos_momento": ["Activar conocimientos previos sobre fracciones"],
                "actividades": [
                    {
                        "nombre": "Exploración con fracciones cotidianas",
                        "descripcion": (
                            "Dialogo sobre situaciones cotidianas que involucran fracciones"
                        ),
                        "duracion_minutos": 15,
                        "tipo_actividad": "grupal",
                        "fase_men": "exploracion",
                        "principios_dua": ["opciones_interes", "opciones_percepcion"]
                    }
                ],
                "ajustes_especificos": ["Instrucciones verbales para toda la clase"],
                "retos_enriquecimiento": []
            },
            "momento_desarrollo": {
                "tipo": "desarrollo",
                "duracion_minutos": 60,
                "objetivos_momento": [
                    "Construir el concepto de fracción equivalente"
                ],
                "actividades": [
                    {
                        "nombre": "Taller con piezas de fracciones",
                        "descripcion": (
                            "Los estudiantes manipulan piezas para descubrir equivalencias"
                        ),
                        "duracion_minutos": 30,
                        "tipo_actividad": "grupal",
                        "fase_men": "estructuracion",
                        "principios_dua": [
                            "opciones_percepcion", "opciones_accion_fisica"
                        ]
                    },
                    {
                        "nombre": "Práctica guiada de equivalencias",
                        "descripcion": (
                            "Ejercicios graduados de identificación de equivalencias"
                        ),
                        "duracion_minutos": 30,
                        "tipo_actividad": "individual",
                        "fase_men": "practica",
                        "principios_dua": ["opciones_lenguaje"]
                    }
                ],
                "ajustes_especificos": [
                    "Material táctil en alto contraste para estudiantes con discapacidad visual"
                ],
                "retos_enriquecimiento": [
                    "Predecir patrones de equivalencia antes de la explicación"
                ]
            },
            "momento_cierre": {
                "tipo": "cierre",
                "duracion_minutos": 15,
                "objetivos_momento": ["Valorar lo aprendido sobre fracciones equivalentes"],
                "actividades": [
                    {
                        "nombre": "Socialización de descubrimientos",
                        "descripcion": (
                            "Cada grupo explica una equivalencia descubierta con material"
                        ),
                        "duracion_minutos": 15,
                        "tipo_actividad": "plenaria",
                        "fase_men": "valoracion",
                        "principios_dua": ["opciones_expresion"]
                    }
                ],
                "ajustes_especificos": [],
                "retos_enriquecimiento": []
            },
            "recursos": [
                {
                    "nombre": "Kit de piezas de fracciones",
                    "tipo": "material_fisico",
                    "descripcion": "Piezas táctiles de fracciones en varios colores",
                    "cantidad": 6,
                    "formatos_accesibles": ["tactil", "alto_contraste"]
                },
                {
                    "nombre": "Video introductorio de fracciones",
                    "tipo": "recurso_digital",
                    "descripcion": "Video corto sobre fracciones en la vida cotidiana",
                    "formatos_accesibles": ["subtitulado", "lengua_senas"]
                }
            ],
            "evaluacion": {
                "tipo": "formativa",
                "criterios": [
                    {
                        "descripcion": "Representa fracciones equivalentes",
                        "peso": 60,
                        "indicadores": ["Usa material concreto", "Dibuja representaciones"]
                    }
                ],
                "instrumentos": ["Rúbrica de observación"],
                "adaptaciones_evaluacion": ["Tiempo adicional"],
                "formas_demostrar_aprendizaje": [
                    "Explicación oral",
                    "Modelo con material concreto",
                    "Representación gráfica"
                ]
            },
            "adaptaciones_dua": [
                {
                    "principio": "opciones_percepcion",
                    "descripcion": "Presentar la información en múltiples formatos",
                    "estudiantes_objetivo": ["discapacidad_visual"]
                }
            ]
        }

    @pytest.mark.asyncio
    async def test_create_full_wizard_payload(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        wizard_payload_completo: dict
    ):
        """POST with the complete wizard payload creates a borrador with all fields"""
        response = await async_client.post(
            "/api/v1/planificaciones/",
            json=wizard_payload_completo,
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()

        assert data["estado"] == "borrador"
        assert len(data["referentes_curriculares"]) == 2
        assert data["referentes_curriculares"][0]["tipo_referente"] == "dba"
        assert data["referentes_curriculares"][1]["codigo"] is None

        assert len(data["perfiles_estudiantes"]) == 2
        perfil_discapacidad = data["perfiles_estudiantes"][0]
        assert perfil_discapacidad["categoria"] == "discapacidad"
        assert perfil_discapacidad["barreras"] == ["Acceso a material visual impreso"]
        assert len(perfil_discapacidad["ajustes_razonables"]) == 2
        assert perfil_discapacidad["tiene_piar"] is True
        assert data["perfiles_estudiantes"][1]["categoria"] == "talento_excepcional"

        assert data["momento_inicio"]["actividades"][0]["fase_men"] == "exploracion"
        assert data["momento_desarrollo"]["ajustes_especificos"] != []
        assert data["momento_desarrollo"]["retos_enriquecimiento"] != []

        assert data["recursos"][0]["formatos_accesibles"] == ["tactil", "alto_contraste"]
        assert data["evaluacion"]["formas_demostrar_aprendizaje"] != []
        assert len(data["adaptaciones_dua"]) == 1

    @pytest.mark.asyncio
    async def test_create_partial_draft_allowed(
        self,
        async_client: AsyncClient,
        auth_headers: dict
    ):
        """Borrador permite guardado parcial: sin objetivos específicos ni momentos"""
        partial = {
            "titulo": "Borrador parcial del wizard",
            "area_conocimiento": "Matemáticas",
            "grado": "3°",
            "duracion_minutos": 90,
            "objetivo_general": "Objetivo general lo bastante largo para validar"
        }
        response = await async_client.post(
            "/api/v1/planificaciones/",
            json=partial,
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["estado"] == "borrador"
        assert data["objetivos_especificos"] == []
        assert data["momento_inicio"] is None
        assert data["referentes_curriculares"] == []

    @pytest.mark.asyncio
    async def test_update_full_payload_persists(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        sample_planificacion_data: dict,
        wizard_payload_completo: dict
    ):
        """PUT with the full wizard payload persists all wizard fields"""
        create_response = await async_client.post(
            "/api/v1/planificaciones/",
            json=sample_planificacion_data,
            headers=auth_headers
        )
        assert create_response.status_code == status.HTTP_201_CREATED
        plan_id = create_response.json()["id"]

        update_response = await async_client.put(
            f"/api/v1/planificaciones/{plan_id}",
            json=wizard_payload_completo,
            headers=auth_headers
        )

        assert update_response.status_code == status.HTTP_200_OK
        data = update_response.json()
        assert data["id"] == plan_id
        assert data["estado"] == "borrador"
        assert len(data["referentes_curriculares"]) == 2
        assert len(data["perfiles_estudiantes"]) == 2
        assert data["momento_desarrollo"]["actividades"][1]["fase_men"] == "practica"
        assert data["recursos"][1]["formatos_accesibles"] == ["subtitulado", "lengua_senas"]

        # GET returns the same complete plan
        get_response = await async_client.get(
            f"/api/v1/planificaciones/{plan_id}",
            headers=auth_headers
        )
        assert get_response.status_code == status.HTTP_200_OK
        fetched = get_response.json()
        assert len(fetched["referentes_curriculares"]) == 2
        assert fetched["momento_inicio"]["duracion_minutos"] == 15

    @pytest.mark.asyncio
    async def test_finalizar_requires_strict_validation(
        self,
        async_client: AsyncClient,
        auth_headers: dict
    ):
        """Transition to finalizado enforces strict validation (objetivos required)"""
        partial = {
            "titulo": "Plan incompleto para finalizar",
            "area_conocimiento": "Matemáticas",
            "grado": "3°",
            "duracion_minutos": 90,
            "objetivo_general": "Objetivo general lo bastante largo para validar"
        }
        create_response = await async_client.post(
            "/api/v1/planificaciones/",
            json=partial,
            headers=auth_headers
        )
        assert create_response.status_code == status.HTTP_201_CREATED
        plan_id = create_response.json()["id"]

        update_response = await async_client.put(
            f"/api/v1/planificaciones/{plan_id}",
            json={"estado": "finalizado"},
            headers=auth_headers
        )

        assert update_response.status_code == status.HTTP_400_BAD_REQUEST
        assert "objetivo específico" in update_response.json()["detail"]

    @pytest.mark.asyncio
    async def test_finalizar_success_with_coherent_plan(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        wizard_payload_completo: dict
    ):
        """A complete, coherent plan can transition to finalizado"""
        create_response = await async_client.post(
            "/api/v1/planificaciones/",
            json=wizard_payload_completo,
            headers=auth_headers
        )
        assert create_response.status_code == status.HTTP_201_CREATED
        plan_id = create_response.json()["id"]

        update_response = await async_client.put(
            f"/api/v1/planificaciones/{plan_id}",
            json={"estado": "finalizado"},
            headers=auth_headers
        )

        assert update_response.status_code == status.HTTP_200_OK
        assert update_response.json()["estado"] == "finalizado"

    @pytest.mark.asyncio
    async def test_update_estado_mantiene_campos_wizard(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        wizard_payload_completo: dict
    ):
        """A estado-only PUT keeps all previously saved wizard fields"""
        create_response = await async_client.post(
            "/api/v1/planificaciones/",
            json=wizard_payload_completo,
            headers=auth_headers
        )
        assert create_response.status_code == status.HTTP_201_CREATED
        plan_id = create_response.json()["id"]

        update_response = await async_client.put(
            f"/api/v1/planificaciones/{plan_id}",
            json={"estado": "en_revision"},
            headers=auth_headers
        )

        assert update_response.status_code == status.HTTP_200_OK
        data = update_response.json()
        assert data["estado"] == "en_revision"
        assert len(data["referentes_curriculares"]) == 2
        assert len(data["perfiles_estudiantes"]) == 2
        assert data["momento_cierre"]["duracion_minutos"] == 15

    @pytest.mark.asyncio
    async def test_stats_include_finalizado(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        wizard_payload_completo: dict
    ):
        """Stats endpoint reports the finalizado counter"""
        # One complete plan (can be finalized) and one draft
        create_response = await async_client.post(
            "/api/v1/planificaciones/",
            json=wizard_payload_completo,
            headers=auth_headers
        )
        assert create_response.status_code == status.HTTP_201_CREATED
        complete_id = create_response.json()["id"]

        draft_response = await async_client.post(
            "/api/v1/planificaciones/",
            json={
                "titulo": "Borrador suelto de estadísticas",
                "area_conocimiento": "Ciencias",
                "grado": "6°",
                "duracion_minutos": 60,
                "objetivo_general": "Objetivo general lo bastante largo para validar"
            },
            headers=auth_headers
        )
        assert draft_response.status_code == status.HTTP_201_CREATED

        finalize_response = await async_client.put(
            f"/api/v1/planificaciones/{complete_id}",
            json={"estado": "finalizado"},
            headers=auth_headers
        )
        assert finalize_response.status_code == status.HTTP_200_OK

        stats_response = await async_client.get(
            "/api/v1/planificaciones/stats",
            headers=auth_headers
        )
        assert stats_response.status_code == status.HTTP_200_OK
        stats = stats_response.json()

        assert "finalizado" in stats
        assert stats["total"] == 2
        assert stats["finalizado"] == 1
        assert stats["borrador"] == 1