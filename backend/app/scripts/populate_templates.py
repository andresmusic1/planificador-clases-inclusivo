import asyncio
import sys
import os
from datetime import datetime
from bson import ObjectId

# Add parent directory to path to import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.models.template import Plantilla, EstructuraPlantilla
from app.models.enums import TipoPlantilla, PrincipioDUA, TipoMomento, TipoActividad
from app.core.database import connect_to_mongo, close_mongo_connection
from app.repositories.plantilla_repository import plantilla_repository


async def create_initial_templates():
    """Create initial templates for the application"""
    print("Creating initial templates...")
    
    # Template 1: General Math Class
    math_template = Plantilla(
        nombre="Clase de Matemáticas General",
        descripcion="Plantilla general para clases de matemáticas con estructura básica y actividades sugeridas",
        area_conocimiento="Matemáticas",
        grado="Múltiple",
        tipo=TipoPlantilla.GENERAL,
        etiquetas=["matemáticas", "general", "básica"],
        estructura=EstructuraPlantilla(
            estructura_momentos={
                "inicio": {
                    "tipo": TipoMomento.INICIO,
                    "duracion_minutos": 15,
                    "principios_dua": [PrincipioDUA.OPCIONES_PERCEPCION, PrincipioDUA.OPCIONES_INTERES]
                },
                "desarrollo": {
                    "tipo": TipoMomento.DESARROLLO,
                    "duracion_minutos": 60,
                    "principios_dua": [PrincipioDUA.OPCIONES_EXPRESION, PrincipioDUA.OPCIONES_COMPRENSION]
                },
                "cierre": {
                    "tipo": TipoMomento.CIERRE,
                    "duracion_minutos": 15,
                    "principios_dua": [PrincipioDUA.OPCIONES_AUTORREGULACION]
                }
            },
            actividades_sugeridas=[
                {
                    "nombre": "Activación de conocimientos previos",
                    "descripcion": "Realizar preguntas para activar conocimientos previos sobre el tema",
                    "duracion_minutos": 10,
                    "tipo_actividad": TipoActividad.PLENARIA
                },
                {
                    "nombre": "Explicación conceptual",
                    "descripcion": "Explicar los conceptos matemáticos usando múltiples representaciones",
                    "duracion_minutos": 20,
                    "tipo_actividad": TipoActividad.TEORICA
                },
                {
                    "nombre": "Práctica guiada",
                    "descripcion": "Resolver ejercicios con guía del docente",
                    "duracion_minutos": 20,
                    "tipo_actividad": TipoActividad.PRACTICA
                },
                {
                    "nombre": "Práctica independiente",
                    "descripcion": "Resolver ejercicios de manera independiente o en grupos pequeños",
                    "duracion_minutos": 20,
                    "tipo_actividad": TipoActividad.INDIVIDUAL
                },
                {
                    "nombre": "Evaluación formativa",
                    "descripcion": "Verificar comprensión mediante preguntas o ejercicios cortos",
                    "duracion_minutos": 10,
                    "tipo_actividad": TipoActividad.EVALUATIVA
                }
            ],
            recursos_sugeridos=[
                {
                    "nombre": "Pizarra",
                    "tipo": "material_fisico",
                    "descripcion": "Para explicaciones y ejemplos"
                },
                {
                    "nombre": "Material manipulativo",
                    "tipo": "material_fisico",
                    "descripcion": "Objetos concretos para representar conceptos matemáticos"
                },
                {
                    "nombre": "Hojas de trabajo",
                    "tipo": "material_fisico",
                    "descripcion": "Ejercicios impresos para práctica"
                }
            ],
            adaptaciones_sugeridas=[
                {
                    "principio": PrincipioDUA.OPCIONES_PERCEPCION,
                    "descripcion": "Ofrecer representaciones visuales y táctiles de conceptos matemáticos"
                },
                {
                    "principio": PrincipioDUA.OPCIONES_EXPRESION,
                    "descripcion": "Permitir múltiples formas de respuesta (oral, escrita, dibujos)"
                }
            ]
        ),
        adaptaciones_predefinidas=[
            {
                "principio": PrincipioDUA.OPCIONES_PERCEPCION,
                "descripcion": "Usar materiales manipulativos para conceptos abstractos",
                "estudiantes_objetivo": ["discapacidad_visual", "dificultades_aprendizaje"]
            },
            {
                "principio": PrincipioDUA.OPCIONES_COMPRENSION,
                "descripcion": "Proporcionar ejemplos adicionales con diferentes niveles de complejidad",
                "estudiantes_objetivo": ["regular", "superdotado", "dificultades_aprendizaje"]
            }
        ],
        es_oficial=True
    )
    
    # Template 2: Language Arts Class
    language_template = Plantilla(
        nombre="Clase de Lenguaje y Literatura",
        descripcion="Plantilla para clases de lenguaje con enfoque en comprensión lectora y producción escrita",
        area_conocimiento="Lenguaje",
        grado="Primaria",
        tipo=TipoPlantilla.GENERAL,
        etiquetas=["lenguaje", "lectura", "escritura", "primaria"],
        estructura=EstructuraPlantilla(
            estructura_momentos={
                "inicio": {
                    "tipo": TipoMomento.INICIO,
                    "duracion_minutos": 15,
                    "principios_dua": [PrincipioDUA.OPCIONES_INTERES, PrincipioDUA.OPCIONES_PERCEPCION]
                },
                "desarrollo": {
                    "tipo": TipoMomento.DESARROLLO,
                    "duracion_minutos": 60,
                    "principios_dua": [PrincipioDUA.OPCIONES_LENGUAJE, PrincipioDUA.OPCIONES_EXPRESION]
                },
                "cierre": {
                    "tipo": TipoMomento.CIERRE,
                    "duracion_minutos": 15,
                    "principios_dua": [PrincipioDUA.OPCIONES_AUTORREGULACION, PrincipioDUA.OPCIONES_ESFUERZO]
                }
            },
            actividades_sugeridas=[
                {
                    "nombre": "Activación de conocimientos previos",
                    "descripcion": "Conversación sobre experiencias relacionadas con el tema de lectura",
                    "duracion_minutos": 10,
                    "tipo_actividad": TipoActividad.PLENARIA
                },
                {
                    "nombre": "Lectura compartida",
                    "descripcion": "Lectura en voz alta con pausas para preguntas y predicciones",
                    "duracion_minutos": 20,
                    "tipo_actividad": TipoActividad.GRUPAL
                },
                {
                    "nombre": "Comprensión lectora",
                    "descripcion": "Actividades para analizar el texto y responder preguntas",
                    "duracion_minutos": 20,
                    "tipo_actividad": TipoActividad.INDIVIDUAL
                },
                {
                    "nombre": "Producción escrita",
                    "descripcion": "Escritura creativa relacionada con la lectura",
                    "duracion_minutos": 20,
                    "tipo_actividad": TipoActividad.INDIVIDUAL
                },
                {
                    "nombre": "Compartir producciones",
                    "descripcion": "Compartir los textos escritos y retroalimentación",
                    "duracion_minutos": 15,
                    "tipo_actividad": TipoActividad.PLENARIA
                }
            ],
            recursos_sugeridos=[
                {
                    "nombre": "Textos de lectura",
                    "tipo": "material_fisico",
                    "descripcion": "Libros o fotocopias con textos apropiados"
                },
                {
                    "nombre": "Cuadernos",
                    "tipo": "material_fisico",
                    "descripcion": "Para actividades de escritura"
                },
                {
                    "nombre": "Imágenes de apoyo",
                    "tipo": "material_fisico",
                    "descripcion": "Ilustraciones relacionadas con la lectura"
                }
            ]
        ),
        adaptaciones_predefinidas=[
            {
                "principio": PrincipioDUA.OPCIONES_PERCEPCION,
                "descripcion": "Proporcionar textos con letra más grande o audiolibros",
                "estudiantes_objetivo": ["discapacidad_visual"]
            },
            {
                "principio": PrincipioDUA.OPCIONES_EXPRESION,
                "descripcion": "Permitir respuestas orales o mediante dibujos",
                "estudiantes_objetivo": ["discapacidad_motora", "dificultades_aprendizaje"]
            }
        ],
        es_oficial=True
    )
    
    # Template 3: Science Experiment Class
    science_template = Plantilla(
        nombre="Clase de Ciencias con Experimento",
        descripcion="Plantilla para clases de ciencias naturales con experimentos prácticos",
        area_conocimiento="Ciencias Naturales",
        grado="Primaria",
        tipo=TipoPlantilla.ESPECIFICA,
        etiquetas=["ciencias", "experimento", "práctica", "primaria"],
        estructura=EstructuraPlantilla(
            estructura_momentos={
                "inicio": {
                    "tipo": TipoMomento.INICIO,
                    "duracion_minutos": 15,
                    "principios_dua": [PrincipioDUA.OPCIONES_INTERES, PrincipioDUA.OPCIONES_PERCEPCION]
                },
                "desarrollo": {
                    "tipo": TipoMomento.DESARROLLO,
                    "duracion_minutos": 60,
                    "principios_dua": [PrincipioDUA.OPCIONES_ACCION_FISICA, PrincipioDUA.OPCIONES_FUNCIONES_EJECUTIVAS]
                },
                "cierre": {
                    "tipo": TipoMomento.CIERRE,
                    "duracion_minutos": 15,
                    "principios_dua": [PrincipioDUA.OPCIONES_COMPRENSION, PrincipioDUA.OPCIONES_AUTORREGULACION]
                }
            },
            actividades_sugeridas=[
                {
                    "nombre": "Presentación del fenómeno",
                    "descripcion": "Demostración o video del fenómeno científico a estudiar",
                    "duracion_minutos": 10,
                    "tipo_actividad": TipoActividad.PLENARIA
                },
                {
                    "nombre": "Formulación de hipótesis",
                    "descripcion": "Los estudiantes formulan hipótesis sobre el fenómeno",
                    "duracion_minutos": 10,
                    "tipo_actividad": TipoActividad.GRUPAL
                },
                {
                    "nombre": "Experimento guiado",
                    "descripcion": "Realización del experimento siguiendo protocolo",
                    "duracion_minutos": 30,
                    "tipo_actividad": TipoActividad.PRACTICA
                },
                {
                    "nombre": "Registro de observaciones",
                    "descripcion": "Documentar resultados y observaciones",
                    "duracion_minutos": 15,
                    "tipo_actividad": TipoActividad.INDIVIDUAL
                },
                {
                    "nombre": "Conclusiones grupales",
                    "descripcion": "Discusión y elaboración de conclusiones",
                    "duracion_minutos": 15,
                    "tipo_actividad": TipoActividad.GRUPAL
                }
            ],
            recursos_sugeridos=[
                {
                    "nombre": "Materiales de experimento",
                    "tipo": "material_fisico",
                    "descripcion": "Materiales específicos para el experimento"
                },
                {
                    "nombre": "Guía de laboratorio",
                    "tipo": "material_fisico",
                    "descripcion": "Instrucciones paso a paso"
                },
                {
                    "nombre": "Cuaderno de ciencias",
                    "tipo": "material_fisico",
                    "descripcion": "Para registrar observaciones"
                },
                {
                    "nombre": "Equipo de seguridad",
                    "tipo": "material_fisico",
                    "descripcion": "Guantes, gafas, etc. según necesidad"
                }
            ]
        ),
        adaptaciones_predefinidas=[
            {
                "principio": PrincipioDUA.OPCIONES_ACCION_FISICA,
                "descripcion": "Proporcionar herramientas adaptadas para manipulación",
                "estudiantes_objetivo": ["discapacidad_motora"]
            },
            {
                "principio": PrincipioDUA.OPCIONES_FUNCIONES_EJECUTIVAS,
                "descripcion": "Ofrecer guías visuales paso a paso del procedimiento",
                "estudiantes_objetivo": ["dificultades_aprendizaje", "discapacidad_cognitiva"]
            }
        ],
        es_oficial=True
    )
    
    # Template 4: Social Studies Project
    social_template = Plantilla(
        nombre="Proyecto de Ciencias Sociales",
        descripcion="Plantilla para proyectos de investigación en ciencias sociales",
        area_conocimiento="Ciencias Sociales",
        grado="Secundaria",
        tipo=TipoPlantilla.PROYECTO,
        etiquetas=["ciencias sociales", "proyecto", "investigación", "secundaria"],
        estructura=EstructuraPlantilla(
            estructura_momentos={
                "inicio": {
                    "tipo": TipoMomento.INICIO,
                    "duracion_minutos": 20,
                    "principios_dua": [PrincipioDUA.OPCIONES_INTERES, PrincipioDUA.OPCIONES_ESFUERZO]
                },
                "desarrollo": {
                    "tipo": TipoMomento.DESARROLLO,
                    "duracion_minutos": 120,
                    "principios_dua": [PrincipioDUA.OPCIONES_FUNCIONES_EJECUTIVAS, PrincipioDUA.OPCIONES_EXPRESION]
                },
                "cierre": {
                    "tipo": TipoMomento.CIERRE,
                    "duracion_minutos": 40,
                    "principios_dua": [PrincipioDUA.OPCIONES_AUTORREGULACION, PrincipioDUA.OPCIONES_COMPRENSION]
                }
            },
            actividades_sugeridas=[
                {
                    "nombre": "Presentación del tema y objetivos",
                    "descripcion": "Introducción al tema de investigación y criterios de evaluación",
                    "duracion_minutos": 20,
                    "tipo_actividad": TipoActividad.PLENARIA
                },
                {
                    "nombre": "Formación de equipos y distribución de roles",
                    "descripcion": "Organización de equipos y asignación de responsabilidades",
                    "duracion_minutos": 15,
                    "tipo_actividad": TipoActividad.GRUPAL
                },
                {
                    "nombre": "Investigación guiada",
                    "descripcion": "Búsqueda y selección de información en fuentes proporcionadas",
                    "duracion_minutos": 45,
                    "tipo_actividad": TipoActividad.GRUPAL
                },
                {
                    "nombre": "Organización de información",
                    "descripcion": "Clasificación y análisis de la información recopilada",
                    "duracion_minutos": 30,
                    "tipo_actividad": TipoActividad.GRUPAL
                },
                {
                    "nombre": "Preparación de presentación",
                    "descripcion": "Elaboración de material para presentar resultados",
                    "duracion_minutos": 30,
                    "tipo_actividad": TipoActividad.GRUPAL
                },
                {
                    "nombre": "Presentaciones grupales",
                    "descripcion": "Exposición de resultados por equipos",
                    "duracion_minutos": 30,
                    "tipo_actividad": TipoActividad.PLENARIA
                },
                {
                    "nombre": "Reflexión y conclusiones",
                    "descripcion": "Discusión sobre aprendizajes y conexiones con la actualidad",
                    "duracion_minutos": 10,
                    "tipo_actividad": TipoActividad.PLENARIA
                }
            ],
            recursos_sugeridos=[
                {
                    "nombre": "Fuentes de información",
                    "tipo": "material_fisico",
                    "descripcion": "Libros, artículos, recursos digitales"
                },
                {
                    "nombre": "Materiales para presentación",
                    "tipo": "material_fisico",
                    "descripcion": "Cartulinas, marcadores, etc."
                },
                {
                    "nombre": "Computadores",
                    "tipo": "herramienta_tecnologica",
                    "descripcion": "Para investigación y preparación de presentaciones"
                },
                {
                    "nombre": "Guía de proyecto",
                    "tipo": "material_fisico",
                    "descripcion": "Instrucciones y criterios de evaluación"
                }
            ]
        ),
        adaptaciones_predefinidas=[
            {
                "principio": PrincipioDUA.OPCIONES_FUNCIONES_EJECUTIVAS,
                "descripcion": "Proporcionar organizadores gráficos y plantillas de planificación",
                "estudiantes_objetivo": ["dificultades_aprendizaje", "discapacidad_cognitiva"]
            },
            {
                "principio": PrincipioDUA.OPCIONES_EXPRESION,
                "descripcion": "Permitir múltiples formatos de presentación (oral, visual, escrito)",
                "estudiantes_objetivo": ["discapacidad_motora", "discapacidad_auditiva", "discapacidad_visual"]
            }
        ],
        es_oficial=True
    )
    
    # Template 5: Inclusive Art Class
    art_template = Plantilla(
        nombre="Clase de Arte Inclusiva",
        descripcion="Plantilla especialmente diseñada para clases de arte inclusivas con múltiples adaptaciones",
        area_conocimiento="Educación Artística",
        grado="Múltiple",
        tipo=TipoPlantilla.ADAPTADA,
        etiquetas=["arte", "inclusión", "creatividad", "adaptaciones"],
        estructura=EstructuraPlantilla(
            estructura_momentos={
                "inicio": {
                    "tipo": TipoMomento.INICIO,
                    "duracion_minutos": 15,
                    "principios_dua": [PrincipioDUA.OPCIONES_PERCEPCION, PrincipioDUA.OPCIONES_INTERES]
                },
                "desarrollo": {
                    "tipo": TipoMomento.DESARROLLO,
                    "duracion_minutos": 60,
                    "principios_dua": [PrincipioDUA.OPCIONES_ACCION_FISICA, PrincipioDUA.OPCIONES_EXPRESION]
                },
                "cierre": {
                    "tipo": TipoMomento.CIERRE,
                    "duracion_minutos": 15,
                    "principios_dua": [PrincipioDUA.OPCIONES_ESFUERZO, PrincipioDUA.OPCIONES_AUTORREGULACION]
                }
            },
            actividades_sugeridas=[
                {
                    "nombre": "Apreciación artística multisensorial",
                    "descripcion": "Exploración de obras de arte a través de múltiples sentidos",
                    "duracion_minutos": 15,
                    "tipo_actividad": TipoActividad.PLENARIA
                },
                {
                    "nombre": "Demostración de técnica",
                    "descripcion": "Explicación y demostración de la técnica artística con múltiples medios",
                    "duracion_minutos": 15,
                    "tipo_actividad": TipoActividad.PLENARIA
                },
                {
                    "nombre": "Creación artística",
                    "descripcion": "Trabajo individual o en parejas para crear obras",
                    "duracion_minutos": 45,
                    "tipo_actividad": TipoActividad.INDIVIDUAL
                },
                {
                    "nombre": "Galería de arte",
                    "descripcion": "Exposición y apreciación de las obras creadas",
                    "duracion_minutos": 15,
                    "tipo_actividad": TipoActividad.PLENARIA
                }
            ],
            recursos_sugeridos=[
                {
                    "nombre": "Materiales artísticos diversos",
                    "tipo": "material_fisico",
                    "descripcion": "Variedad de materiales adaptados a diferentes necesidades"
                },
                {
                    "nombre": "Herramientas adaptadas",
                    "tipo": "material_fisico",
                    "descripcion": "Pinceles con agarre especial, tijeras adaptadas, etc."
                },
                {
                    "nombre": "Ejemplos táctiles",
                    "tipo": "material_fisico",
                    "descripcion": "Reproducciones táctiles de obras de arte"
                },
                {
                    "nombre": "Instrucciones visuales",
                    "tipo": "material_fisico",
                    "descripcion": "Guías paso a paso con imágenes"
                }
            ]
        ),
        adaptaciones_predefinidas=[
            {
                "principio": PrincipioDUA.OPCIONES_PERCEPCION,
                "descripcion": "Proporcionar descripciones verbales detalladas de imágenes visuales",
                "estudiantes_objetivo": ["discapacidad_visual"]
            },
            {
                "principio": PrincipioDUA.OPCIONES_ACCION_FISICA,
                "descripcion": "Ofrecer herramientas con adaptaciones para agarre y estabilidad",
                "estudiantes_objetivo": ["discapacidad_motora"]
            },
            {
                "principio": PrincipioDUA.OPCIONES_LENGUAJE,
                "descripcion": "Complementar instrucciones verbales con demostraciones visuales",
                "estudiantes_objetivo": ["discapacidad_auditiva", "dificultades_aprendizaje"]
            },
            {
                "principio": PrincipioDUA.OPCIONES_EXPRESION,
                "descripcion": "Permitir múltiples medios para expresión artística (digital, manual, mixta)",
                "estudiantes_objetivo": ["discapacidad_motora", "discapacidad_visual"]
            },
            {
                "principio": PrincipioDUA.OPCIONES_ESFUERZO,
                "descripcion": "Proporcionar opciones de complejidad graduada en las actividades",
                "estudiantes_objetivo": ["discapacidad_cognitiva", "superdotado"]
            }
        ],
        es_oficial=True
    )
    
    # Save templates to database
    templates = [math_template, language_template, science_template, social_template, art_template]
    
    for template in templates:
        await plantilla_repository.create_plantilla(template)
        print(f"Created template: {template.nombre}")
    
    print("Initial templates created successfully!")


async def main():
    """Main function to run the script"""
    try:
        # El script corre fuera de la app (cuyos lifespan eventos abren la
        # conexión), así que debe inicializarla él mismo.
        await connect_to_mongo()
        await create_initial_templates()
    except Exception as e:
        print(f"Error creating templates: {e}")
    finally:
        await close_mongo_connection()


if __name__ == "__main__":
    asyncio.run(main())