from enum import Enum


class TipoEstudiante(str, Enum):
    REGULAR = "regular"
    NECESIDADES_ESPECIALES = "necesidades_especiales"
    SUPERDOTADO = "superdotado"
    DIFICULTADES_APRENDIZAJE = "dificultades_aprendizaje"
    DISCAPACIDAD_VISUAL = "discapacidad_visual"
    DISCAPACIDAD_AUDITIVA = "discapacidad_auditiva"
    DISCAPACIDAD_MOTORA = "discapacidad_motora"
    DISCAPACIDAD_COGNITIVA = "discapacidad_cognitiva"


class TipoPlantilla(str, Enum):
    GENERAL = "general"
    ESPECIFICA = "especifica"
    ADAPTADA = "adaptada"
    PROYECTO = "proyecto"
    EVALUACION = "evaluacion"


class TipoMomento(str, Enum):
    INICIO = "inicio"
    DESARROLLO = "desarrollo"
    CIERRE = "cierre"


class TipoActividad(str, Enum):
    INDIVIDUAL = "individual"
    GRUPAL = "grupal"
    PLENARIA = "plenaria"
    PRACTICA = "practica"
    TEORICA = "teorica"
    EVALUATIVA = "evaluativa"
    LUDICA = "ludica"


class PrincipioDUA(str, Enum):
    # Principio 1: Proporcionar múltiples medios de representación
    OPCIONES_PERCEPCION = "opciones_percepcion"
    OPCIONES_LENGUAJE = "opciones_lenguaje"
    OPCIONES_COMPRENSION = "opciones_comprension"
    
    # Principio 2: Proporcionar múltiples medios de acción y expresión
    OPCIONES_ACCION_FISICA = "opciones_accion_fisica"
    OPCIONES_EXPRESION = "opciones_expresion"
    OPCIONES_FUNCIONES_EJECUTIVAS = "opciones_funciones_ejecutivas"
    
    # Principio 3: Proporcionar múltiples formas de implicación
    OPCIONES_INTERES = "opciones_interes"
    OPCIONES_ESFUERZO = "opciones_esfuerzo"
    OPCIONES_AUTORREGULACION = "opciones_autorregulacion"


class EstadoPlanificacion(str, Enum):
    BORRADOR = "borrador"
    EN_REVISION = "en_revision"
    APROBADA = "aprobada"
    ARCHIVADA = "archivada"
    FINALIZADO = "finalizado"


class CategoriaPerfil(str, Enum):
    """
    Categorías de perfiles de estudiantes para el enfoque inclusivo
    (wizard, paso 2). Basadas en Decreto 1421 y el DUA.
    """
    REGULAR = "regular"
    DISCAPACIDAD = "discapacidad"
    APRENDIZAJE_NEURODIVERGENCIA = "aprendizaje_neurodivergencia"
    TALENTO_EXCEPCIONAL = "talento_excepcional"


class TipoReferenteCurricular(str, Enum):
    """Tipos de referentes curriculares colombianos (wizard, paso 1)."""
    EBC = "ebc"  # Estándares Básicos de Competencia
    DBA = "dba"  # Derechos de Aprendizaje


class FaseMEN(str, Enum):
    """
    Fases de la secuencia didáctica del MEN (sub-bloques dentro de los
    momentos de clase, wizard pasos 3-5):
    Exploración → Estructuración → Práctica → Transferencia → Valoración.
    """
    EXPLORACION = "exploracion"
    ESTRUCTURACION = "estructuracion"
    PRACTICA = "practica"
    TRANSFERENCIA = "transferencia"
    VALORACION = "valoracion"


class FormatoAccesible(str, Enum):
    """
    Formatos accesibles en los que puede estar disponible un recurso
    (wizard, paso 6), para garantizar el acceso a todos los estudiantes.
    """
    VISUAL = "visual"
    ALTO_CONTRASTE = "alto_contraste"
    TACTIL = "tactil"
    AUDITIVO = "auditivo"
    SUBTITULADO = "subtitulado"
    LECTURA_FACIL = "lectura_facil"
    LENGUA_SENAS = "lengua_senas"
    AMPLIADO = "ampliado"


class TipoRecurso(str, Enum):
    MATERIAL_FISICO = "material_fisico"
    RECURSO_DIGITAL = "recurso_digital"
    HERRAMIENTA_TECNOLOGICA = "herramienta_tecnologica"
    ESPACIO_FISICO = "espacio_fisico"
    RECURSO_HUMANO = "recurso_humano"


class TipoEvaluacion(str, Enum):
    DIAGNOSTICA = "diagnostica"
    FORMATIVA = "formativa"
    SUMATIVA = "sumativa"
    AUTOEVALUACION = "autoevaluacion"
    COEVALUACION = "coevaluacion"
    HETEROEVALUACION = "heteroevaluacion"


class UserRole(str, Enum):
    TEACHER = "teacher"
    ADMIN = "admin"


class UserStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"