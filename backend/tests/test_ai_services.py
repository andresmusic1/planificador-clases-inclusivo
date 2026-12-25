"""
Tests for the AI services layer.

Covers:
- FallbackAIService: rule-based suggestions using real DUA principle values.
- OpenAIService: behaviour with a fully mocked OpenAI client (no network).
- AIServiceFactory: fallback logic when no API key is configured.
- AIService interface compliance.
"""

import json
from typing import Any, Dict, List
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.core.config import settings
from app.models.enums import PrincipioDUA
from app.services.ai.base import AIService
from app.services.ai.factory import AIServiceFactory
from app.services.ai.fallback_service import FallbackAIService
from app.services.ai.openai_service import OpenAIService


VALID_PRINCIPIOS = {p.value for p in PrincipioDUA}


def _make_completion(content: str) -> MagicMock:
    """Build a fake chat completion response (choices[0].message.content)."""
    choice = MagicMock()
    choice.message.content = content
    response = MagicMock()
    response.choices = [choice]
    return response


class MockAIService(AIService):
    """Concrete AI service used to verify the interface contract."""

    async def suggest_activities(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        return [
            {
                "nombre": "Lectura compartida en pares",
                "descripcion": "Actividad de lectura colaborativa con apoyos visuales.",
                "duracion_minutos": 20,
                "principios_dua": ["opciones_percepcion", "opciones_lenguaje"],
                "recursos": ["Textos adaptados", "Audio"]
            }
        ]

    async def suggest_adaptations(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        return [
            {
                "descripcion": "Proporcionar apoyos visuales para las instrucciones",
                "principio_dua": "opciones_percepcion",
                "beneficiarios": [1, 2]
            }
        ]

    async def review_lesson_plan(self, lesson_plan: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "fortalezas": ["Objetivos claros y alcanzables"],
            "areas_mejora": ["Falta cobertura de principios DUA"],
            "sugerencias": ["Incluir más opciones de expresión para los estudiantes"],
            "calificacion_dua": 7.5
        }

    async def chat(self, messages: List[Dict[str, str]], context: Dict[str, Any] = None) -> str:
        return "Respuesta de prueba del asistente"


class TestAIServiceInterface:
    """Test the AIService interface contract."""

    def test_service_interface_implementation(self):
        """Test that MockAIService properly implements the AIService interface"""
        service = MockAIService()

        # Check that all required methods exist
        assert hasattr(service, 'suggest_activities')
        assert hasattr(service, 'suggest_adaptations')
        assert hasattr(service, 'review_lesson_plan')
        assert hasattr(service, 'chat')

        # Check that methods are callable
        assert callable(service.suggest_activities)
        assert callable(service.suggest_adaptations)
        assert callable(service.review_lesson_plan)
        assert callable(service.chat)

    def test_concrete_service_is_ai_service(self):
        """Any concrete subclass can be instantiated and is an AIService."""
        service = MockAIService()
        assert isinstance(service, AIService)
        assert isinstance(FallbackAIService(), AIService)

class TestFallbackAIService:
    """Test the rule-based fallback AI service."""

    @pytest.fixture
    def service(self):
        return FallbackAIService()

    # ---- suggest_activities ----

    @pytest.mark.asyncio
    async def test_suggest_activities_matematicas_inicio(self, service):
        """Math area + inicio returns the activation activity."""
        activities = await service.suggest_activities({
            "area_conocimiento": "Matemáticas",
            "tipo_momento": "inicio"
        })
        assert len(activities) == 1
        activity = activities[0]
        assert activity["nombre"] == "Activación de conocimientos previos"
        assert activity["principios_dua"] == ["opciones_percepcion", "opciones_interes"]
        assert activity["duracion_minutos"] == 10
        assert isinstance(activity["recursos"], list) and activity["recursos"]

    @pytest.mark.asyncio
    async def test_suggest_activities_lenguaje_desarrollo(self, service):
        """Language area + desarrollo returns the text analysis activity."""
        activities = await service.suggest_activities({
            "area_conocimiento": "Lenguaje",
            "tipo_momento": "desarrollo"
        })
        assert activities[0]["nombre"] == "Análisis de texto"
        assert activities[0]["principios_dua"] == ["opciones_percepcion", "opciones_comprension"]

    @pytest.mark.asyncio
    async def test_suggest_activities_general_cierre(self, service):
        """Unknown area + cierre falls back to the exit ticket."""
        activities = await service.suggest_activities({
            "area_conocimiento": "Educación artística",
            "tipo_momento": "cierre"
        })
        assert activities[0]["nombre"] == "Ticket de salida"
        assert activities[0]["principios_dua"] == ["opciones_expresion", "opciones_autorregulacion"]

    @pytest.mark.asyncio
    async def test_suggest_activities_principios_siempre_validos(self, service):
        """Every principle returned must be a real PrincipioDUA value."""
        combinations = [
            ("Matemáticas", "inicio"), ("Matemáticas", "desarrollo"), ("Matemáticas", "cierre"),
            ("Ciencias naturales", "inicio"), ("Ciencias naturales", "desarrollo"),
            ("Ciencias naturales", "cierre"), ("Humanidades", "inicio"),
            ("Humanidades", "desarrollo"), ("Humanidades", "cierre"),
        ]
        for area, momento in combinations:
            activities = await service.suggest_activities({
                "area_conocimiento": area,
                "tipo_momento": momento
            })
            assert len(activities) == 1
            activity = activities[0]
            assert set(activity.keys()) >= {"nombre", "descripcion", "duracion_minutos", "principios_dua", "recursos"}
            assert len(activity["descripcion"]) >= 10
            assert activity["duracion_minutos"] > 0
            for principio in activity["principios_dua"]:
                assert principio in VALID_PRINCIPIOS, f"invalid principle {principio!r} for {area}/{momento}"
    # ---- suggest_adaptations ----

    @pytest.mark.asyncio
    async def test_suggest_adaptations_sin_perfiles(self, service):
        """With no student profiles, three general adaptations are returned."""
        adaptations = await service.suggest_adaptations({"perfiles_estudiantes": []})
        assert len(adaptations) == 3
        for adaptation in adaptations:
            assert set(adaptation.keys()) == {"descripcion", "principio_dua", "beneficiarios"}
            assert adaptation["principio_dua"] in VALID_PRINCIPIOS
            assert adaptation["beneficiarios"] == []

    @pytest.mark.asyncio
    async def test_suggest_adaptations_necesidad_visual(self, service):
        """A visually impaired student gets a perception-based adaptation."""
        perfiles = [{
            "tipo": "estudiante",
            "necesidades_especiales": ["ceguera"],
            "desafios": [],
            "fortalezas": []
        }]
        adaptations = await service.suggest_adaptations({"perfiles_estudiantes": perfiles})
        assert len(adaptations) == 3  # 1 específica + 2 generales
        especifica = adaptations[0]
        assert especifica["principio_dua"] == "opciones_percepcion"
        assert especifica["beneficiarios"] == [1]

    @pytest.mark.asyncio
    async def test_suggest_adaptations_multiples_necesidades(self, service):
        """Visual and auditory needs produce targeted adaptations with correct beneficiaries."""
        perfiles = [
            {"necesidades_especiales": ["ceguera"], "desafios": [], "fortalezas": []},
            {"necesidades_especiales": ["hipoacusia"], "desafios": [], "fortalezas": []},
        ]
        adaptations = await service.suggest_adaptations({"perfiles_estudiantes": perfiles})
        assert len(adaptations) == 3
        visual = next(a for a in adaptations if a["principio_dua"] == "opciones_percepcion")
        auditiva = next(a for a in adaptations if a["principio_dua"] == "opciones_lenguaje")
        assert visual["beneficiarios"] == [1]
        assert auditiva["beneficiarios"] == [2]

    # ---- review_lesson_plan ----

    @pytest.mark.asyncio
    async def test_review_plan_completo(self, service):
        """A full plan (3 momentos, all 3 DUA guides, 6 activities) scores 9.5."""
        lesson_plan = {
            "titulo": "Plan completo",
            "momento_inicio": {
                "actividades": [
                    {"principios_dua": ["opciones_percepcion"]},
                    {"principios_dua": ["opciones_lenguaje"]},
                ],
                "principios_dua": ["opciones_comprension"],
            },
            "momento_desarrollo": {
                "actividades": [
                    {"principios_dua": ["opciones_accion_fisica", "opciones_expresion"]},
                    {"principios_dua": ["opciones_funciones_ejecutivas"]},
                ],
                "principios_dua": [],
            },
            "momento_cierre": {
                "actividades": [
                    {"principios_dua": ["opciones_interes", "opciones_esfuerzo"]},
                    {"principios_dua": ["opciones_autorregulacion"]},
                ],
                "principios_dua": [],
            },
        }
        review = await service.review_lesson_plan(lesson_plan)
        assert len(review["fortalezas"]) == 3
        assert review["areas_mejora"] == []
        assert review["sugerencias"] == []
        assert review["calificacion_dua"] == 9.5

    @pytest.mark.asyncio
    async def test_review_plan_vacio(self, service):
        """An empty plan gets no strengths and a neutral 5.0 score."""
        review = await service.review_lesson_plan({"titulo": "Plan vacío"})
        assert review["fortalezas"] == []
        assert len(review["areas_mejora"]) == 3
        assert len(review["sugerencias"]) == 3
        assert review["calificacion_dua"] == 5.0

    # ---- chat ----

    @pytest.mark.asyncio
    async def test_chat_pregunta_dua(self, service):
        """DUA questions return the three-guide explanation."""
        response = await service.chat([{"role": "user", "content": "¿Qué es el DUA?"}])
        assert "Diseño Universal para el Aprendizaje" in response
        assert "Decreto 1421" in response

    @pytest.mark.asyncio
    async def test_chat_pregunta_decreto_1421(self, service):
        """Decree 1421 questions return the PIAR-focused response."""
        response = await service.chat([{"role": "user", "content": "¿Qué dice el Decreto 1421?"}])
        assert "1421" in response
        assert "PIAR" in response

    @pytest.mark.asyncio
    async def test_chat_pregunta_actividades(self, service):
        """Activity-related questions return inclusive activity advice."""
        response = await service.chat([{"role": "user", "content": "Necesito ideas de actividad para mi clase"}])
        assert "inclusivas" in response

    @pytest.mark.asyncio
    async def test_chat_respuesta_generica(self, service):
        """Unrelated questions return the offline notice."""
        response = await service.chat([{"role": "user", "content": "hola"}])
        assert "no está disponible" in response

    @pytest.mark.asyncio
    async def test_chat_usa_ultimo_mensaje_usuario(self, service):
        """Only the last user message drives the canned response."""
        messages = [
            {"role": "user", "content": "¿Qué es el DUA?"},
            {"role": "assistant", "content": "El DUA tiene tres guías..."},
            {"role": "user", "content": "Gracias"},
        ]
        response = await service.chat(messages)
        assert "no está disponible" in response

class TestOpenAIService:
    """Test the OpenAI service with a fully mocked client (no network)."""

    @pytest.fixture
    def openai_mock(self):
        """OpenAIService whose AsyncOpenAI client is a MagicMock."""
        with patch("app.services.ai.openai_service.AsyncOpenAI") as mock_client_cls:
            client = MagicMock()
            mock_client_cls.return_value = client
            service = OpenAIService()
            yield service, client, mock_client_cls

    def test_service_initialization(self, openai_mock):
        """Service builds its client and model from settings."""
        service, client, mock_client_cls = openai_mock
        assert isinstance(service, AIService)
        assert service.model == settings.OPENAI_MODEL
        mock_client_cls.assert_called_once_with(
            api_key=settings.OPENAI_API_KEY, base_url=None
        )

    def test_service_uses_custom_base_url_and_model(self, monkeypatch):
        """OPENAI_BASE_URL/OPENAI_MODEL redirigen el cliente (Groq, llama.cpp…)."""
        monkeypatch.setattr(settings, "OPENAI_BASE_URL", "https://api.groq.com/openai/v1")
        monkeypatch.setattr(settings, "OPENAI_MODEL", "openai/gpt-oss-120b")
        with patch("app.services.ai.openai_service.AsyncOpenAI") as mock_client_cls:
            service = OpenAIService()
        assert service.model == "openai/gpt-oss-120b"
        mock_client_cls.assert_called_once_with(
            api_key=settings.OPENAI_API_KEY,
            base_url="https://api.groq.com/openai/v1",
        )

    @pytest.mark.asyncio
    async def test_suggest_activities_parses_json(self, openai_mock):
        """Valid JSON from the API is returned as-is."""
        service, client, _ = openai_mock
        mock_activities = [
            {
                "nombre": "Reto de fracciones",
                "descripcion": "Los estudiantes resuelven problemas de fracciones con material concreto.",
                "duracion_minutos": 20,
                "principios_dua": ["opciones_accion_fisica"],
                "recursos": ["Fracciones manipulables"]
            }
        ]
        client.chat.completions.create = AsyncMock(
            return_value=_make_completion(json.dumps(mock_activities))
        )

        result = await service.suggest_activities({
            "area_conocimiento": "Matemáticas",
            "grado": "5°",
            "tipo_momento": "desarrollo"
        })

        assert result == mock_activities
        client.chat.completions.create.assert_called_once()

    @pytest.mark.asyncio
    async def test_suggest_activities_invalid_json(self, openai_mock):
        """Unparseable responses fall back to a contingency activity."""
        service, client, _ = openai_mock
        client.chat.completions.create = AsyncMock(
            return_value=_make_completion("esto no es JSON válido")
        )

        result = await service.suggest_activities({"area_conocimiento": "Matemáticas"})

        assert len(result) == 1
        assert result[0]["nombre"] == "Actividad de contingencia"
        assert result[0]["principios_dua"] == ["opciones_percepcion"]

    @pytest.mark.asyncio
    async def test_suggest_activities_api_error_raises(self, openai_mock):
        """API errors propagate so the caller can return a 503."""
        service, client, _ = openai_mock
        client.chat.completions.create = AsyncMock(side_effect=Exception("API error"))

        with pytest.raises(Exception):
            await service.suggest_activities({"area_conocimiento": "Matemáticas"})

    @pytest.mark.asyncio
    async def test_suggest_adaptations_invalid_json(self, openai_mock):
        """Unparseable adaptation responses fall back to a general adaptation."""
        service, client, _ = openai_mock
        client.chat.completions.create = AsyncMock(return_value=_make_completion("no json"))

        result = await service.suggest_adaptations({
            "perfiles_estudiantes": [{"necesidades_especiales": [], "fortalezas": [], "desafios": []}]
        })

        assert len(result) == 1
        assert result[0]["principio_dua"] == "opciones_percepcion"
        assert result[0]["beneficiarios"] == [1, 2]

    @pytest.mark.asyncio
    async def test_review_lesson_plan_parses_json(self, openai_mock):
        """Valid review JSON is returned as-is."""
        service, client, _ = openai_mock
        mock_review = {
            "fortalezas": ["Objetivos alineados"],
            "areas_mejora": ["Poca cobertura DUA"],
            "sugerencias": ["Añadir opciones de expresión"],
            "calificacion_dua": 8.0
        }
        client.chat.completions.create = AsyncMock(
            return_value=_make_completion(json.dumps(mock_review))
        )

        result = await service.review_lesson_plan({"titulo": "Plan de prueba"})

        assert result == mock_review

    @pytest.mark.asyncio
    async def test_review_lesson_plan_api_error_raises(self, openai_mock):
        """API errors propagate from review_lesson_plan."""
        service, client, _ = openai_mock
        client.chat.completions.create = AsyncMock(side_effect=Exception("API error"))

        with pytest.raises(Exception):
            await service.review_lesson_plan({"titulo": "Plan de prueba"})

    @pytest.mark.asyncio
    async def test_chat_success(self, openai_mock):
        """Chat returns the completion content."""
        service, client, _ = openai_mock
        client.chat.completions.create = AsyncMock(
            return_value=_make_completion("Respuesta del asistente")
        )

        result = await service.chat([{"role": "user", "content": "Hola"}])

        assert result == "Respuesta del asistente"

    @pytest.mark.asyncio
    async def test_chat_api_error_returns_notice(self, openai_mock):
        """Chat never raises: API errors return a friendly notice."""
        service, client, _ = openai_mock
        client.chat.completions.create = AsyncMock(side_effect=Exception("API error"))

        result = await service.chat([{"role": "user", "content": "Hola"}])

        assert "Lo siento" in result

    @pytest.mark.asyncio
    async def test_chat_context_enriches_system_message(self, openai_mock):
        """Context (area/grado) is appended to the system message."""
        service, client, _ = openai_mock
        client.chat.completions.create = AsyncMock(return_value=_make_completion("OK"))

        await service.chat(
            [{"role": "user", "content": "Hola"}],
            context={"area_conocimiento": "Matemáticas", "grado": "5°"}
        )

        kwargs = client.chat.completions.create.call_args.kwargs
        system_message = kwargs["messages"][0]
        assert system_message["role"] == "system"
        assert "Matemáticas" in system_message["content"]
        assert "5°" in system_message["content"]


class TestAIServiceFactory:
    """Test the factory fallback logic."""

    @pytest.fixture(autouse=True)
    def clear_instances(self):
        """Isolate the class-level instance cache between tests."""
        AIServiceFactory._instances.clear()
        yield
        AIServiceFactory._instances.clear()

    @pytest.mark.asyncio
    async def test_fallback_without_api_key(self, monkeypatch):
        """Without an API key the factory returns the fallback service."""
        monkeypatch.setattr(settings, "OPENAI_API_KEY", "")
        service = await AIServiceFactory.get_service("openai")
        assert isinstance(service, FallbackAIService)

    @pytest.mark.asyncio
    async def test_openai_with_api_key(self, monkeypatch):
        """With an API key configured, the OpenAI service is created."""
        monkeypatch.setattr(settings, "OPENAI_API_KEY", "sk-test-key")
        with patch("app.services.ai.openai_service.AsyncOpenAI") as mock_client_cls:
            service = await AIServiceFactory.get_service("openai")
        assert isinstance(service, OpenAIService)
        mock_client_cls.assert_called_once_with(api_key="sk-test-key", base_url=None)

    @pytest.mark.asyncio
    async def test_unknown_provider_returns_fallback(self, monkeypatch):
        """Unknown providers silently fall back instead of raising."""
        monkeypatch.setattr(settings, "OPENAI_API_KEY", "sk-test-key")
        service = await AIServiceFactory.get_service("proveedor-inexistente")
        assert isinstance(service, FallbackAIService)

    @pytest.mark.asyncio
    async def test_instance_is_cached(self, monkeypatch):
        """Repeated requests for the same provider return the same instance."""
        monkeypatch.setattr(settings, "OPENAI_API_KEY", "sk-test-key")
        with patch("app.services.ai.openai_service.AsyncOpenAI"):
            first = await AIServiceFactory.get_service("openai")
            second = await AIServiceFactory.get_service("openai")
        assert first is second