"""
Integration tests for POST /api/v1/validation/validate-payload.

Este endpoint valida borradores del wizard que aún no están guardados:
recibe el payload completo de la planificación, la construye en memoria con
estado=borrador (validación laxa) y devuelve el ComplianceReport.
"""
import pytest
from httpx import AsyncClient
from fastapi import status


class TestValidatePayloadAPI:
    """Integration tests for the validate-payload endpoint (wizard paso 7)"""

    @pytest.fixture
    def payload_parcial(self):
        """Borrador parcial: solo campos básicos, sin objetivos ni momentos"""
        return {
            "titulo": "Borrador parcial para validar",
            "area_conocimiento": "Matemáticas",
            "grado": "3°",
            "duracion_minutos": 90,
            "objetivo_general": "Objetivo general lo bastante largo para validar"
        }

    @pytest.fixture
    def payload_barreras_sin_ajustes(self):
        """Perfil con barreras declaradas pero ningún mecanismo de apoyo"""
        return {
            "titulo": "Plan con barreras sin atender",
            "area_conocimiento": "Matemáticas",
            "grado": "5°",
            "duracion_minutos": 90,
            "objetivo_general": "Objetivo general lo bastante largo para validar",
            "objetivos_especificos": ["Objetivo específico de prueba"],
            "perfiles_estudiantes": [
                {
                    "tipo": "discapacidad_visual",
                    "categoria": "discapacidad",
                    "barreras": ["Acceso a material visual impreso"],
                    "ajustes_razonables": [],
                    "tiene_piar": True
                }
            ]
        }

    @pytest.fixture
    def payload_barreras_atendidas(self):
        """Perfil con barreras y adaptaciones DUA que las atienden"""
        return {
            "titulo": "Plan con barreras atendidas",
            "area_conocimiento": "Matemáticas",
            "grado": "5°",
            "duracion_minutos": 90,
            "objetivo_general": "Objetivo general lo bastante largo para validar",
            "objetivos_especificos": ["Objetivo específico de prueba"],
            "perfiles_estudiantes": [
                {
                    "tipo": "discapacidad_visual",
                    "categoria": "discapacidad",
                    "barreras": ["Acceso a material visual impreso"],
                    "ajustes_razonables": ["Material en alto contraste"],
                    "tiene_piar": True
                }
            ],
            "adaptaciones_dua": [
                {
                    "principio": "opciones_percepcion",
                    "descripcion": "Presentar la información en múltiples formatos"
                }
            ]
        }

    @pytest.mark.asyncio
    async def test_validate_payload_parcial_success(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        payload_parcial: dict
    ):
        """Un borrador parcial se valida sin error (estado=borrador → laxo)"""
        response = await async_client.post(
            "/api/v1/validation/validate-payload",
            json=payload_parcial,
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["success"] is True
        assert data["processing_time_ms"] >= 0

        report = data["report"]
        assert report is not None
        # El plan es efímero: usa un ObjectId temporal autogenerado
        assert report["planificacion_id"]
        assert len(report["planificacion_id"]) == 24
        assert "udl_validation" in report
        assert "decree_1421_validation" in report
        assert "educational_standards_validation" in report
        assert "compliance_score" in report
        assert "total_issues" in report

    @pytest.mark.asyncio
    async def test_validate_payload_completo_success(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        payload_parcial: dict
    ):
        """Un payload con momentos y evaluación completa también valida"""
        payload = dict(payload_parcial)
        payload["momento_inicio"] = {
            "tipo": "inicio",
            "duracion_minutos": 15,
            "actividades": [
                {
                    "nombre": "Exploración inicial",
                    "descripcion": "Activación de conocimientos previos",
                    "duracion_minutos": 15,
                    "tipo_actividad": "grupal",
                    "fase_men": "exploracion",
                    "principios_dua": ["opciones_interes"]
                }
            ]
        }
        payload["evaluacion"] = {
            "tipo": "formativa",
            "formas_demostrar_aprendizaje": ["Explicación oral", "Dibujo"]
        }

        response = await async_client.post(
            "/api/v1/validation/validate-payload",
            json=payload,
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["success"] is True

    @pytest.mark.asyncio
    async def test_validate_payload_unauthorized(
        self,
        async_client: AsyncClient,
        payload_parcial: dict
    ):
        """Sin token no se puede validar"""
        response = await async_client.post(
            "/api/v1/validation/validate-payload",
            json=payload_parcial
        )

        # HTTPBearer (auto_error=True) responde 403 cuando falta la cabecera
        # Authorization; el 401 queda reservado para tokens inválidos/expirados.
        assert response.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.asyncio
    async def test_validate_payload_titulo_corto_422(
        self,
        async_client: AsyncClient,
        auth_headers: dict
    ):
        """Las constraints de FastAPI (título < 5) siguen devolviendo 422"""
        invalid = {
            "titulo": "abc",
            "area_conocimiento": "Matemáticas",
            "grado": "3°",
            "duracion_minutos": 90,
            "objetivo_general": "Objetivo general lo bastante largo para validar"
        }
        response = await async_client.post(
            "/api/v1/validation/validate-payload",
            json=invalid,
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    @pytest.mark.asyncio
    async def test_validate_payload_duracion_fuera_de_rango_422(
        self,
        async_client: AsyncClient,
        auth_headers: dict
    ):
        """duración < 30 min viola la constraint del payload → 422"""
        invalid = {
            "titulo": "Título válido de planificación",
            "area_conocimiento": "Matemáticas",
            "grado": "3°",
            "duracion_minutos": 10,
            "objetivo_general": "Objetivo general lo bastante largo para validar"
        }
        response = await async_client.post(
            "/api/v1/validation/validate-payload",
            json=invalid,
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    @pytest.mark.asyncio
    async def test_validate_payload_barreras_sin_ajustes_genera_warning(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        payload_barreras_sin_ajustes: dict
    ):
        """Barreras declaradas sin ningún mecanismo de apoyo → issue WARNING"""
        response = await async_client.post(
            "/api/v1/validation/validate-payload",
            json=payload_barreras_sin_ajustes,
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_200_OK
        report = response.json()["report"]
        decree = report["decree_1421_validation"]

        codes = [issue["code"] for issue in decree["issues"]]
        assert "DECREE_1421_BARRERAS_UNADDRESSED" in codes

        issue = next(
            i for i in decree["issues"]
            if i["code"] == "DECREE_1421_BARRERAS_UNADDRESSED"
        )
        assert issue["severity"] == "warning"
        assert "perfiles_estudiantes.barreras" == issue["field"]

    @pytest.mark.asyncio
    async def test_validate_payload_barreras_atendidas_sin_warning(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        payload_barreras_atendidas: dict
    ):
        """Con adaptaciones DUA presentes, no se genera el issue de barreras"""
        response = await async_client.post(
            "/api/v1/validation/validate-payload",
            json=payload_barreras_atendidas,
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_200_OK
        report = response.json()["report"]
        decree = report["decree_1421_validation"]

        codes = [issue["code"] for issue in decree["issues"]]
        assert "DECREE_1421_BARRERAS_UNADDRESSED" not in codes

    @pytest.mark.asyncio
    async def test_validate_payload_sin_barreras_sin_warning(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        payload_parcial: dict
    ):
        """Sin perfiles con barreras no se genera ningún issue de barreras"""
        payload = dict(payload_parcial)
        payload["perfiles_estudiantes"] = [
            {
                "tipo": "regular",
                "categoria": "regular",
                "barreras": []
            }
        ]

        response = await async_client.post(
            "/api/v1/validation/validate-payload",
            json=payload,
            headers=auth_headers
        )

        assert response.status_code == status.HTTP_200_OK
        report = response.json()["report"]
        codes = [
            issue["code"]
            for issue in report["decree_1421_validation"]["issues"]
        ]
        assert "DECREE_1421_BARRERAS_UNADDRESSED" not in codes