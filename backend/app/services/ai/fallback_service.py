from typing import Dict, List, Any, Optional
import logging

from app.services.ai.base import AIService

logger = logging.getLogger(__name__)


def _get_field(obj: Any, name: str, default: Any = None) -> Any:
    """Read a field from a dict or an object (pydantic model) defensively."""
    if isinstance(obj, dict):
        return obj.get(name, default)
    return getattr(obj, name, default)


class FallbackAIService(AIService):
    """
    Fallback implementation of the AIService interface.
    Used when primary AI services are unavailable.

    Provides rule-based suggestions that follow the three DUA guidelines
    and their nine options (valores del enum PrincipioDUA).
    """

    async def suggest_activities(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Provide pre-defined activity suggestions.

        Args:
            context: Dictionary containing context information for suggestions

        Returns:
            List of pre-defined activities
        """
        logger.info("Using fallback service for activity suggestions")

        area = str(context.get("area_conocimiento", "")).lower()
        momento = str(context.get("tipo_momento", "")).lower()

        # Basic activities for different subject areas and class moments
        if "matemátic" in area or "matematic" in area:
            if "inicio" in momento:
                return [
                    {
                        "nombre": "Activación de conocimientos previos",
                        "descripcion": "Los estudiantes resuelven 3-5 problemas sencillos relacionados con el tema anterior para activar conocimientos previos.",
                        "duracion_minutos": 10,
                        "principios_dua": ["opciones_percepcion", "opciones_interes"],
                        "recursos": ["Hojas de trabajo", "Lápiz"]
                    }
                ]
            elif "desarrollo" in momento:
                return [
                    {
                        "nombre": "Resolución de problemas en grupos",
                        "descripcion": "Los estudiantes trabajan en grupos pequeños para resolver problemas aplicando los conceptos aprendidos, usando material concreto cuando sea necesario.",
                        "duracion_minutos": 25,
                        "principios_dua": ["opciones_accion_fisica", "opciones_funciones_ejecutivas"],
                        "recursos": ["Hojas de trabajo", "Materiales manipulativos"]
                    }
                ]
            else:  # cierre
                return [
                    {
                        "nombre": "Síntesis de conceptos",
                        "descripcion": "Los estudiantes crean un mapa conceptual o resumen de los conceptos aprendidos.",
                        "duracion_minutos": 15,
                        "principios_dua": ["opciones_lenguaje", "opciones_expresion"],
                        "recursos": ["Papel", "Lápices de colores"]
                    }
                ]
        elif "lenguaje" in area or "español" in area or "espanol" in area:
            if "inicio" in momento:
                return [
                    {
                        "nombre": "Lluvia de ideas",
                        "descripcion": "Los estudiantes realizan una lluvia de ideas sobre el tema de la clase, pudiendo aportar oralmente o por escrito.",
                        "duracion_minutos": 10,
                        "principios_dua": ["opciones_interes", "opciones_lenguaje"],
                        "recursos": ["Pizarra", "Marcadores"]
                    }
                ]
            elif "desarrollo" in momento:
                return [
                    {
                        "nombre": "Análisis de texto",
                        "descripcion": "Los estudiantes leen y analizan un texto relacionado con el tema de la clase, con apoyos de glosario y lectura en pairs cuando sea necesario.",
                        "duracion_minutos": 25,
                        "principios_dua": ["opciones_percepcion", "opciones_comprension"],
                        "recursos": ["Textos impresos", "Guía de análisis", "Glosario"]
                    }
                ]
            else:  # cierre
                return [
                    {
                        "nombre": "Reflexión escrita",
                        "descripcion": "Los estudiantes escriben una breve reflexión sobre lo aprendido, con la opción de grabarla en audio.",
                        "duracion_minutos": 15,
                        "principios_dua": ["opciones_expresion", "opciones_autorregulacion"],
                        "recursos": ["Cuaderno", "Lápiz", "Dispositivo de grabación (opcional)"]
                    }
                ]
        elif "ciencia" in area or "natural" in area or "biolog" in area or "quím" in area or "quim" in area or "física" in area or "fisica" in area:
            if "inicio" in momento:
                return [
                    {
                        "nombre": "Exploración con preguntas guía",
                        "descripcion": "El docente plantea preguntas guía sobre fenómenos observables para activar conocimientos previos y generar interés.",
                        "duracion_minutos": 10,
                        "principios_dua": ["opciones_interes", "opciones_percepcion"],
                        "recursos": ["Objetos o imágenes del fenómeno", "Pizarra"]
                    }
                ]
            elif "desarrollo" in momento:
                return [
                    {
                        "nombre": "Experimento o actividad práctica",
                        "descripcion": "Los estudiantes realizan una actividad práctica o experimento guiado para explorar el concepto, con roles rotativos dentro del grupo.",
                        "duracion_minutos": 30,
                        "principios_dua": ["opciones_accion_fisica", "opciones_funciones_ejecutivas"],
                        "recursos": ["Materiales del experimento", "Guía paso a paso", "Tabla de registro"]
                    }
                ]
            else:  # cierre
                return [
                    {
                        "nombre": "Explicación del aprendizaje",
                        "descripcion": "Los estudiantes explican con sus palabras lo aprendido, usando esquema, dibujo o explicación oral.",
                        "duracion_minutos": 15,
                        "principios_dua": ["opciones_expresion", "opciones_lenguaje"],
                        "recursos": ["Hojas de registro", "Materiales de dibujo"]
                    }
                ]
        else:  # general activities for any subject
            if "inicio" in momento:
                return [
                    {
                        "nombre": "Preguntas guía",
                        "descripcion": "El docente plantea preguntas guía para activar conocimientos previos y generar interés.",
                        "duracion_minutos": 10,
                        "principios_dua": ["opciones_interes", "opciones_percepcion"],
                        "recursos": ["Pizarra", "Marcadores"]
                    }
                ]
            elif "desarrollo" in momento:
                return [
                    {
                        "nombre": "Trabajo colaborativo",
                        "descripcion": "Los estudiantes trabajan en grupos para desarrollar una actividad relacionada con el tema, con roles definidos.",
                        "duracion_minutos": 25,
                        "principios_dua": ["opciones_funciones_ejecutivas", "opciones_interes"],
                        "recursos": ["Materiales según el tema", "Guía de trabajo"]
                    }
                ]
            else:  # cierre
                return [
                    {
                        "nombre": "Ticket de salida",
                        "descripcion": "Los estudiantes completan un ticket de salida con 3 cosas que aprendieron, 2 que les interesaron y 1 pregunta que tienen.",
                        "duracion_minutos": 10,
                        "principios_dua": ["opciones_expresion", "opciones_autorregulacion"],
                        "recursos": ["Tarjetas", "Lápices"]
                    }
                ]

    async def suggest_adaptations(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Provide pre-defined adaptation suggestions.

        Args:
            context: Dictionary containing context information for adaptations

        Returns:
            List of pre-defined adaptations
        """
        logger.info("Using fallback service for adaptation suggestions")

        # Extract student profiles to check for specific needs
        perfiles = context.get("perfiles_estudiantes", []) or []

        def _necesidades(perfil: Any) -> List[str]:
            necesidades = _get_field(perfil, "necesidades_especiales", []) or []
            desafios = _get_field(perfil, "desafios", []) or []
            tipo = str(_get_field(perfil, "tipo", "") or "").lower()
            return [str(n).lower() for n in list(necesidades) + list(desafios)] + [tipo]

        # Check for common special needs
        has_visual_needs = False
        has_auditory_needs = False
        has_motor_needs = False
        has_cognitive_needs = False

        for perfil in perfiles:
            necesidades = _necesidades(perfil)

            if any(need in ["visual", "ceguera", "baja visión", "baja vision", "daltonismo", "discapacidad_visual"] for need in necesidades):
                has_visual_needs = True

            if any(need in ["auditiva", "sordera", "hipoacusia", "discapacidad_auditiva"] for need in necesidades):
                has_auditory_needs = True

            if any(need in ["motriz", "motora", "movilidad reducida", "discapacidad_motora"] for need in necesidades):
                has_motor_needs = True

            if any(need in ["cognitiva", "aprendizaje", "atención", "atencion", "tdah", "tea", "discapacidad_cognitiva", "dificultades_aprendizaje"] for need in necesidades):
                has_cognitive_needs = True

        def _beneficiarios(claves: List[str]) -> List[int]:
            return [
                i + 1
                for i, perfil in enumerate(perfiles)
                if any(clave in need for need in _necesidades(perfil) for clave in claves)
            ]

        # Provide adaptations based on identified needs
        adaptations: List[Dict[str, Any]] = []

        if has_visual_needs:
            adaptations.append({
                "descripcion": "Proporcionar materiales en formatos alternativos (audio, braille, alto contraste)",
                "principio_dua": "opciones_percepcion",
                "beneficiarios": _beneficiarios(["visual", "ceguera", "baja visión", "baja vision", "daltonismo", "discapacidad_visual"])
            })

        if has_auditory_needs:
            adaptations.append({
                "descripcion": "Incluir apoyos visuales para todas las instrucciones verbales y subtitular contenido audiovisual",
                "principio_dua": "opciones_lenguaje",
                "beneficiarios": _beneficiarios(["auditiva", "sordera", "hipoacusia", "discapacidad_auditiva"])
            })

        if has_motor_needs:
            adaptations.append({
                "descripcion": "Permitir respuestas alternativas que no requieran motricidad fina (oral, digital o por terceras personas)",
                "principio_dua": "opciones_accion_fisica",
                "beneficiarios": _beneficiarios(["motriz", "motora", "movilidad reducida", "discapacidad_motora"])
            })

        if has_cognitive_needs:
            adaptations.append({
                "descripcion": "Dividir las instrucciones en pasos más pequeños y secuenciales, con apoyos visuales de la secuencia",
                "principio_dua": "opciones_comprension",
                "beneficiarios": _beneficiarios(["cognitiva", "aprendizaje", "atención", "atencion", "tdah", "tea", "discapacidad_cognitiva", "dificultades_aprendizaje"])
            })

        # Add general adaptations if no specific needs were identified or as additional options
        if not adaptations or len(adaptations) < 3:
            general_adaptations = [
                {
                    "descripcion": "Proporcionar instrucciones tanto verbales como escritas",
                    "principio_dua": "opciones_percepcion",
                    "beneficiarios": list(range(1, len(perfiles) + 1))
                },
                {
                    "descripcion": "Ofrecer múltiples formas de demostrar el aprendizaje (escrito, oral, visual)",
                    "principio_dua": "opciones_expresion",
                    "beneficiarios": list(range(1, len(perfiles) + 1))
                },
                {
                    "descripcion": "Permitir tiempo adicional para completar las actividades",
                    "principio_dua": "opciones_funciones_ejecutivas",
                    "beneficiarios": list(range(1, len(perfiles) + 1))
                }
            ]

            # Add general adaptations until we have at least 3
            for adaptation in general_adaptations:
                if adaptation["descripcion"] not in [a["descripcion"] for a in adaptations]:
                    adaptations.append(adaptation)
                    if len(adaptations) >= 3:
                        break

        return adaptations

    async def review_lesson_plan(self, lesson_plan: Dict[str, Any]) -> Dict[str, Any]:
        """
        Provide a basic review of a lesson plan.

        Args:
            lesson_plan: Dictionary containing the complete lesson plan

        Returns:
            Dictionary with basic review feedback
        """
        logger.info("Using fallback service for lesson plan review")

        # Count activities in each moment (momentos may be None)
        inicio = lesson_plan.get("momento_inicio") or {}
        desarrollo = lesson_plan.get("momento_desarrollo") or {}
        cierre = lesson_plan.get("momento_cierre") or {}

        inicio_activities = len(_get_field(inicio, "actividades", []) or [])
        desarrollo_activities = len(_get_field(desarrollo, "actividades", []) or [])
        cierre_activities = len(_get_field(cierre, "actividades", []) or [])

        # Count DUA principles coverage (9 opciones del enum PrincipioDUA)
        principios_dua = set()
        for momento in (inicio, desarrollo, cierre):
            for principio in _get_field(momento, "principios_dua", []) or []:
                principios_dua.add(str(getattr(principio, "value", principio)))

            for actividad in _get_field(momento, "actividades", []) or []:
                for principio in _get_field(actividad, "principios_dua", []) or []:
                    principios_dua.add(str(getattr(principio, "value", principio)))

        # Adaptaciones DUA declaradas a nivel de planificación
        for adaptacion in lesson_plan.get("adaptaciones_dua", []) or []:
            principio = _get_field(adaptacion, "principio", None)
            if principio is not None:
                principios_dua.add(str(getattr(principio, "value", principio)))

        # Agrupar por las 3 guías DUA
        guia_representacion = {"opciones_percepcion", "opciones_lenguaje", "opciones_comprension"}
        guia_accion_expresion = {"opciones_accion_fisica", "opciones_expresion", "opciones_funciones_ejecutivas"}
        guia_implicacion = {"opciones_interes", "opciones_esfuerzo", "opciones_autorregulacion"}

        guias_cubiertas = [
            guia for guia in (guia_representacion, guia_accion_expresion, guia_implicacion)
            if principios_dua & guia
        ]

        # Basic review based on structure and DUA coverage
        fortalezas: List[str] = []
        areas_mejora: List[str] = []
        sugerencias: List[str] = []
        calificacion_dua = 5.0  # Default rating

        # Check structure
        if inicio_activities > 0 and desarrollo_activities > 0 and cierre_activities > 0:
            fortalezas.append("El plan incluye los tres momentos de la clase (inicio, desarrollo y cierre)")
            calificacion_dua += 1.5
        else:
            areas_mejora.append("Asegurar que el plan incluya actividades para los tres momentos de la clase")
            sugerencias.append("Añadir al menos una actividad para cada momento de la clase")

        # Check DUA principles coverage
        if len(guias_cubiertas) >= 3:
            fortalezas.append("El plan incorpora las tres guías del DUA (representación, acción y expresión, e implicación)")
            calificacion_dua += 2.0
        elif len(guias_cubiertas) == 2:
            fortalezas.append("El plan incorpora dos de las tres guías del DUA")
            areas_mejora.append("Ampliar la cobertura de principios DUA")
            sugerencias.append("Incorporar actividades que apliquen la guía DUA faltante")
            calificacion_dua += 1.0
        elif len(guias_cubiertas) == 1:
            areas_mejora.append("Mejorar la cobertura de principios DUA")
            sugerencias.append("Incorporar actividades que apliquen las tres guías del DUA")
            calificacion_dua += 0.5
        else:
            areas_mejora.append("El plan no declara principios DUA")
            sugerencias.append("Incorporar actividades que apliquen los principios del Diseño Universal para el Aprendizaje")

        # Check activity count
        total_activities = inicio_activities + desarrollo_activities + cierre_activities
        if total_activities >= 5:
            fortalezas.append("El plan incluye una variedad de actividades")
            calificacion_dua += 1.0
        elif total_activities > 0:
            areas_mejora.append("Aumentar la variedad de actividades")
            sugerencias.append("Añadir más actividades para enriquecer la experiencia de aprendizaje")
        else:
            areas_mejora.append("El plan no incluye actividades")
            sugerencias.append("Añadir actividades para cada momento de la clase")

        return {
            "fortalezas": fortalezas,
            "areas_mejora": areas_mejora,
            "sugerencias": sugerencias,
            "calificacion_dua": min(10.0, calificacion_dua)  # Cap at 10.0
        }

    async def chat(self, messages: List[Dict[str, str]], context: Optional[Dict[str, Any]] = None) -> str:
        """
        Provide a basic response to chat messages.

        Args:
            messages: List of message dictionaries with 'role' and 'content' keys
            context: Optional dictionary with additional context information

        Returns:
            String containing a pre-defined response
        """
        logger.info("Using fallback service for chat")

        # Get the last user message
        last_message = ""
        for message in reversed(messages):
            if message.get("role") == "user":
                last_message = message.get("content", "").lower()
                break

        # Check for common questions and provide pre-defined responses
        if "dua" in last_message or "principios" in last_message or "diseño universal" in last_message:
            return """
            El Diseño Universal para el Aprendizaje (DUA) se organiza en tres guías con nueve opciones cada una:

            1. Proporcionar múltiples medios de representación (el "qué" del aprendizaje):
               opciones de percepción, de lenguaje y de comprensión.

            2. Proporcionar múltiples medios de acción y expresión (el "cómo" del aprendizaje):
               opciones de acción física, de expresión y de funciones ejecutivas.

            3. Proporcionar múltiples formas de implicación (el "por qué" del aprendizaje):
               opciones de interés, de esfuerzo y de autorregulación.

            Estos principios ayudan a crear un entorno de aprendizaje accesible para todos los estudiantes, en línea con el Decreto 1421 de 2017.
            """

        elif "decreto 1421" in last_message:
            return """
            El Decreto 1421 de 2017 reglamenta la educación inclusiva en Colombia para la atención educativa a la población con discapacidad. Establece que las instituciones educativas deben:

            1. Garantizar el acceso, permanencia y calidad educativa
            2. Implementar ajustes razonables y apoyos necesarios
            3. Desarrollar Planes Individuales de Ajustes Razonables (PIAR)
            4. Promover la participación de las familias

            Es fundamental incorporar estos elementos en la planificación de clases inclusivas.
            """

        elif "actividad" in last_message or "sugerencia" in last_message:
            return """
            Para crear actividades inclusivas, considere:

            1. Ofrecer múltiples formas de presentar la información
            2. Permitir diferentes formas de demostrar el aprendizaje
            3. Utilizar materiales accesibles para todos los estudiantes
            4. Incorporar trabajo colaborativo y apoyo entre pares
            5. Establecer tiempos flexibles según las necesidades

            Recuerde documentar las adaptaciones específicas para estudiantes con necesidades educativas especiales.
            """

        else:
            return """
            En este momento, el asistente de IA no está disponible.

            Puede continuar con la planificación de su clase siguiendo las guías del Diseño Universal para el Aprendizaje (DUA):

            1. Incluya múltiples formas de representación de la información
            2. Permita diferentes formas de acción y expresión
            3. Proporcione múltiples formas de implicación y motivación

            Si necesita ayuda específica, intente nuevamente más tarde o consulte los recursos de planificación disponibles en la plataforma.
            """
