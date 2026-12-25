from typing import Dict, List, Any, Optional
import json
import logging
from openai import AsyncOpenAI

from app.core.config import settings
from app.services.ai.base import AIService

logger = logging.getLogger(__name__)

# Valores válidos del enum PrincipioDUA (app.models.enums)
PRINCIPIOS_DUA_VALIDOS = [
    "opciones_percepcion",
    "opciones_lenguaje",
    "opciones_comprension",
    "opciones_accion_fisica",
    "opciones_expresion",
    "opciones_funciones_ejecutivas",
    "opciones_interes",
    "opciones_esfuerzo",
    "opciones_autorregulacion",
]


class OpenAIService(AIService):
    """
    OpenAI implementation of the AIService interface.
    """

    def __init__(self):
        """Initialize the client from settings.

        Usa OPENAI_API_KEY siempre; OPENAI_BASE_URL permite apuntar a
        cualquier endpoint compatible con OpenAI (Groq, Gemini, OpenRouter o
        un llama.cpp local en desarrollo) — vacío queda el endpoint oficial.
        """
        self.client = AsyncOpenAI(
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL or None,
        )
        self.model = settings.OPENAI_MODEL

    async def _generate_completion(self, messages: List[Dict[str, str]]) -> str:
        """
        Generate a completion using the OpenAI API.

        Args:
            messages: List of message dictionaries with 'role' and 'content' keys

        Returns:
            String containing the AI response
        """
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
            )
            # content puede ser None según el tipo de la API; normalizar a ""
            return response.choices[0].message.content or ""
        except Exception as e:
            logger.error(f"Error generating OpenAI completion: {str(e)}")
            raise

    async def suggest_activities(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generate activity suggestions based on the provided context using OpenAI.

        Args:
            context: Dictionary containing context information for suggestions

        Returns:
            List of suggested activities as dictionaries
        """
        # Prepare the prompt with context information
        area = context.get("area_conocimiento", "")
        grado = context.get("grado", "")
        objetivo = context.get("objetivo", "")
        momento = context.get("tipo_momento", "")
        duracion = context.get("duracion_minutos", 0)

        prompt = f"""
        Genera 3 sugerencias de actividades para una clase de {area} para estudiantes de {grado}.

        Objetivo de aprendizaje: {objetivo}
        Momento de la clase: {momento}
        Duración aproximada: {duracion} minutos

        Para cada actividad, proporciona:
        1. Nombre de la actividad
        2. Descripción detallada
        3. Duración en minutos
        4. Principios DUA aplicados, usando EXACTAMENTE alguno de estos valores: {PRINCIPIOS_DUA_VALIDOS}
        5. Recursos necesarios

        Responde en formato JSON con la siguiente estructura:
        [
            {{
                "nombre": "Nombre de la actividad",
                "descripcion": "Descripción detallada",
                "duracion_minutos": 15,
                "principios_dua": ["opciones_percepcion", "opciones_expresion"],
                "recursos": ["Recurso 1", "Recurso 2"]
            }}
        ]
        """

        messages = [
            {"role": "system", "content": "Eres un asistente especializado en planificación de clases inclusivas siguiendo el Diseño Universal para el Aprendizaje (DUA): tres guías (representación, acción y expresión, implicación) con nueve opciones. Responde siempre en JSON válido y en español."},
            {"role": "user", "content": prompt}
        ]

        try:
            response_text = await self._generate_completion(messages)
            # Parse JSON response
            activities = json.loads(response_text)
            return activities
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing JSON from OpenAI response: {str(e)}")
            # Return a fallback response
            return [{"nombre": "Actividad de contingencia",
                     "descripcion": "No se pudieron generar sugerencias. Por favor, intente nuevamente.",
                     "duracion_minutos": 15,
                     "principios_dua": ["opciones_percepcion"],
                     "recursos": ["Papel", "Lápiz"]}]
        except Exception as e:
            logger.error(f"Error in suggest_activities: {str(e)}")
            raise

    async def suggest_adaptations(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generate UDL adaptation suggestions based on the provided context.

        Args:
            context: Dictionary containing context information for adaptations

        Returns:
            List of suggested adaptations as dictionaries
        """
        # Extract student profiles and activity details
        perfiles = context.get("perfiles_estudiantes", [])
        actividad = context.get("actividad", {})

        # Create a description of student profiles
        perfiles_texto = ""
        for i, perfil in enumerate(perfiles):
            necesidades = ", ".join(perfil.get("necesidades_especiales", []))
            fortalezas = ", ".join(perfil.get("fortalezas", []))
            desafios = ", ".join(perfil.get("desafios", []))

            perfiles_texto += f"""
            Perfil {i+1}:
            - Necesidades especiales: {necesidades}
            - Fortalezas: {fortalezas}
            - Desafíos: {desafios}
            """

        prompt = f"""
        Genera adaptaciones DUA para la siguiente actividad considerando los perfiles de estudiantes:

        Actividad: {actividad.get('nombre', '')}
        Descripción: {actividad.get('descripcion', '')}

        Perfiles de estudiantes:
        {perfiles_texto}

        Para cada adaptación, proporciona:
        1. Descripción de la adaptación
        2. Principio DUA aplicado, usando EXACTAMENTE uno de estos valores: {PRINCIPIOS_DUA_VALIDOS}
        3. Beneficiarios (índices 1-based de los perfiles de estudiantes que se benefician)

        Responde en formato JSON con la siguiente estructura:
        [
            {{
                "descripcion": "Descripción de la adaptación",
                "principio_dua": "opciones_percepcion",
                "beneficiarios": [1, 2]
            }}
        ]
        """

        messages = [
            {"role": "system", "content": "Eres un especialista en educación inclusiva y adaptaciones según el Diseño Universal para el Aprendizaje (DUA). Responde siempre en JSON válido y en español."},
            {"role": "user", "content": prompt}
        ]

        try:
            response_text = await self._generate_completion(messages)
            # Parse JSON response
            adaptations = json.loads(response_text)
            return adaptations
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing JSON from OpenAI response: {str(e)}")
            # Return a fallback response
            return [{"descripcion": "Proporcionar instrucciones tanto verbales como escritas",
                     "principio_dua": "opciones_percepcion",
                     "beneficiarios": [1, 2]}]
        except Exception as e:
            logger.error(f"Error in suggest_adaptations: {str(e)}")
            raise

    async def review_lesson_plan(self, lesson_plan: Dict[str, Any]) -> Dict[str, Any]:
        """
        Review a complete lesson plan and provide feedback.

        Args:
            lesson_plan: Dictionary containing the complete lesson plan

        Returns:
            Dictionary with review feedback and suggestions
        """
        # Extract key information from the lesson plan
        titulo = lesson_plan.get("titulo", "")
        objetivo = lesson_plan.get("objetivo_general", "")
        momentos = []

        if lesson_plan.get("momento_inicio"):
            momentos.append(f"Inicio: {len(lesson_plan['momento_inicio'].get('actividades', []))} actividades")

        if lesson_plan.get("momento_desarrollo"):
            momentos.append(f"Desarrollo: {len(lesson_plan['momento_desarrollo'].get('actividades', []))} actividades")

        if lesson_plan.get("momento_cierre"):
            momentos.append(f"Cierre: {len(lesson_plan['momento_cierre'].get('actividades', []))} actividades")

        momentos_texto = "\n".join(momentos)

        # Count DUA principles coverage
        principios_dua = set()
        for momento_key in ["momento_inicio", "momento_desarrollo", "momento_cierre"]:
            momento = lesson_plan.get(momento_key)
            if momento:
                for principio in momento.get("principios_dua", []):
                    principios_dua.add(str(getattr(principio, "value", principio)))

                for actividad in momento.get("actividades", []):
                    for principio in actividad.get("principios_dua", []):
                        principios_dua.add(str(getattr(principio, "value", principio)))

        prompt = f"""
        Revisa el siguiente plan de clase y proporciona retroalimentación constructiva:

        Título: {titulo}
        Objetivo general: {objetivo}

        Estructura:
        {momentos_texto}

        Principios DUA cubiertos: {', '.join(sorted(principios_dua))}

        Proporciona retroalimentación sobre:
        1. Alineación entre objetivos y actividades
        2. Cobertura de principios DUA
        3. Estructura y flujo de la clase
        4. Sugerencias de mejora

        Responde en formato JSON con la siguiente estructura:
        {{
            "fortalezas": ["Fortaleza 1", "Fortaleza 2"],
            "areas_mejora": ["Área de mejora 1", "Área de mejora 2"],
            "sugerencias": ["Sugerencia 1", "Sugerencia 2"],
            "calificacion_dua": 8.5
        }}
        """

        messages = [
            {"role": "system", "content": "Eres un experto en evaluación de planes de clase inclusivos según el Diseño Universal para el Aprendizaje (DUA). Responde siempre en JSON válido y en español."},
            {"role": "user", "content": prompt}
        ]

        try:
            response_text = await self._generate_completion(messages)
            # Parse JSON response
            review = json.loads(response_text)
            return review
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing JSON from OpenAI response: {str(e)}")
            # Return a fallback response
            return {
                "fortalezas": ["El plan incluye actividades variadas"],
                "areas_mejora": ["Considerar ampliar la cobertura de principios DUA"],
                "sugerencias": ["Añadir más opciones de representación para el contenido"],
                "calificacion_dua": 7.0
            }
        except Exception as e:
            logger.error(f"Error in review_lesson_plan: {str(e)}")
            raise

    async def chat(self, messages: List[Dict[str, str]], context: Optional[Dict[str, Any]] = None) -> str:
        """
        Generate a response to a chat message with optional context.

        Args:
            messages: List of message dictionaries with 'role' and 'content' keys
            context: Optional dictionary with additional context information

        Returns:
            String containing the AI response
        """
        # Add system message with context if provided
        system_message = {
            "role": "system",
            "content": "Eres un asistente especializado en planificación de clases inclusivas siguiendo el Diseño Universal para el Aprendizaje (DUA)."
        }

        if context:
            # Add context information to system message
            area = context.get("area_conocimiento", "")
            grado = context.get("grado", "")

            if area and grado:
                system_message["content"] += f" Estás ayudando con una planificación para {area} en {grado}."

            # Add information about current step in the wizard
            paso_actual = context.get("paso_actual", "")
            if paso_actual:
                system_message["content"] += f" El usuario está actualmente en el paso '{paso_actual}' del asistente de planificación."

        # Prepend system message to the messages list
        all_messages = [system_message] + messages

        try:
            return await self._generate_completion(all_messages)
        except Exception as e:
            logger.error(f"Error in chat: {str(e)}")
            return "Lo siento, no puedo responder en este momento. Por favor, intenta nuevamente más tarde."
