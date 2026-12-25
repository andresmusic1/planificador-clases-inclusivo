// =============================================================================
// Constantes del wizard de planificación (7 pasos), alineadas con los enums
// del backend (backend/app/models/enums.py). Los términos de dominio están
// en español: DUA, Decreto 1421, EBC/DBA, momentos inicio/desarrollo/cierre.
// =============================================================================

import {
  CategoriaPerfil,
  FormatoAccesible,
  FaseMEN,
  PrincipioDUA,
  TipoActividad,
  TipoEvaluacion,
  TipoEstudiante,
  TipoMomento,
  TipoRecurso,
} from '../types';

// --- Guías del DUA (3 guías, 3 opciones cada una = 9 principios) ---

export interface GuiaDUA {
  id: string;
  label: string;
  descripcion: string;
  opciones: PrincipioDUA[];
}

/** Las 3 guías del DUA agrupan las 9 opciones del enum PrincipioDUA.
 *  Marcar una guía selecciona sus 3 opciones; el docente puede ajustar
 *  cada opción individualmente (decisión A del diseño del wizard). */
export const GUIAS_DUA: GuiaDUA[] = [
  {
    id: 'representacion',
    label: 'Representación',
    descripcion: 'Múltiples medios de representación (el «qué» del aprendizaje)',
    opciones: ['opciones_percepcion', 'opciones_lenguaje', 'opciones_comprension'],
  },
  {
    id: 'accion_expresion',
    label: 'Acción y Expresión',
    descripcion: 'Múltiples medios de acción y expresión (el «cómo» del aprendizaje)',
    opciones: ['opciones_accion_fisica', 'opciones_expresion', 'opciones_funciones_ejecutivas'],
  },
  {
    id: 'implicacion',
    label: 'Implicación',
    descripcion: 'Múltiples formas de implicación (el «por qué» del aprendizaje)',
    opciones: ['opciones_interes', 'opciones_esfuerzo', 'opciones_autorregulacion'],
  },
];

export const OPCIONES_DUA_LABELS: Record<PrincipioDUA, string> = {
  opciones_percepcion: 'Opciones de percepción',
  opciones_lenguaje: 'Opciones de lenguaje',
  opciones_comprension: 'Opciones de comprensión',
  opciones_accion_fisica: 'Opciones de acción física',
  opciones_expresion: 'Opciones de expresión',
  opciones_funciones_ejecutivas: 'Opciones de funciones ejecutivas',
  opciones_interes: 'Opciones de interés',
  opciones_esfuerzo: 'Opciones de esfuerzo y perseverancia',
  opciones_autorregulacion: 'Opciones de autorregulación',
};

// --- Fases de la secuencia didáctica MEN (sub-bloques de los momentos) ---

export interface FaseMENInfo {
  value: FaseMEN;
  label: string;
  descripcion: string;
}

export const FASES_MEN_INFO: FaseMENInfo[] = [
  {
    value: 'exploracion',
    label: 'Exploración',
    descripcion: 'Activación de conocimientos previos, exploración del entorno y motivación.',
  },
  {
    value: 'estructuracion',
    label: 'Estructuración',
    descripcion: 'Presentación y organización de la nueva información y los conceptos clave.',
  },
  {
    value: 'practica',
    label: 'Práctica / Ejecución',
    descripcion: 'Ejercicio guiado y autónomo para consolidar los aprendizajes.',
  },
  {
    value: 'transferencia',
    label: 'Transferencia',
    descripcion: 'Aplicación de lo aprendido a situaciones nuevas y reales.',
  },
  {
    value: 'valoracion',
    label: 'Valoración',
    descripcion: 'Evaluación de lo aprendido y metacognición (¿qué aprendí y cómo?).',
  },
];

/** Fases MEN asociadas a cada paso del wizard (momentos de clase):
 *  paso 3 = Exploración; paso 4 = Estructuración + Práctica/Ejecución;
 *  paso 5 = Transferencia + Valoración. */
export const FASES_MEN_POR_MOMENTO: Record<TipoMomento, FaseMEN[]> = {
  inicio: ['exploracion'],
  desarrollo: ['estructuracion', 'practica'],
  cierre: ['transferencia', 'valoracion'],
};

// --- Momentos de clase ---

export interface MomentoInfo {
  value: TipoMomento;
  label: string;
  subtitulo: string;
}

export const MOMENTOS_INFO: Record<TipoMomento, MomentoInfo> = {
  inicio: { value: 'inicio', label: 'Momento de Inicio', subtitulo: 'Exploración' },
  desarrollo: {
    value: 'desarrollo',
    label: 'Momento de Desarrollo',
    subtitulo: 'Estructuración y Práctica / Ejecución',
  },
  cierre: {
    value: 'cierre',
    label: 'Momento de Cierre',
    subtitulo: 'Transferencia y Valoración',
  },
};

// --- Perfiles de estudiantes (paso 2) ---

export interface CategoriaPerfilInfo {
  value: CategoriaPerfil;
  label: string;
  descripcion: string;
  badgeClass: string;
}

/** Las 3 categorías inclusivas (más 'regular') del wizard, paso 2. */
export const CATEGORIAS_PERFIL_INFO: CategoriaPerfilInfo[] = [
  {
    value: 'discapacidad',
    label: 'Discapacidad',
    descripcion:
      'Estudiantes con discapacidad, en el marco del Decreto 1421 de 2017: ajustes razonables y PIAR.',
    badgeClass: 'bg-purple-100 text-purple-800 dark:bg-purple-900/40 dark:text-purple-300',
  },
  {
    value: 'aprendizaje_neurodivergencia',
    label: 'Trastornos del aprendizaje / Neurodivergencia',
    descripcion:
      'Discapacidad intelectual, TDAH, dislexia, TEA y otras condiciones del neurodesarrollo.',
    badgeClass: 'bg-sky-100 text-sky-800 dark:bg-sky-900/40 dark:text-sky-300',
  },
  {
    value: 'talento_excepcional',
    label: 'Capacidades y talentos excepcionales',
    descripcion:
      'Altas capacidades y talentos: requieren retos de enriquecimiento y profundización.',
    badgeClass: 'bg-amber-100 text-amber-800 dark:bg-amber-900/40 dark:text-amber-300',
  },
  {
    value: 'regular',
    label: 'Estudiante regular',
    descripcion: 'Estudiantes sin barreras identificadas para el aprendizaje.',
    badgeClass: 'bg-gray-100 text-gray-700 dark:bg-gray-700 dark:text-gray-300',
  },
];

export const TIPOS_ESTUDIANTE_LABELS: Record<TipoEstudiante, string> = {
  regular: 'Regular',
  necesidades_especiales: 'Necesidades especiales',
  superdotado: 'Superdotado',
  dificultades_aprendizaje: 'Dificultades de aprendizaje',
  discapacidad_visual: 'Discapacidad visual',
  discapacidad_auditiva: 'Discapacidad auditiva',
  discapacidad_motora: 'Discapacidad motora',
  discapacidad_cognitiva: 'Discapacidad cognitiva',
};

// --- Recursos y evaluación (paso 6) ---

export const FORMATOS_ACCESIBLE_LABELS: Record<FormatoAccesible, string> = {
  visual: 'Visual',
  alto_contraste: 'Alto contraste',
  tactil: 'Táctil',
  auditivo: 'Auditivo',
  subtitulado: 'Subtitulado',
  lectura_facil: 'Lectura fácil',
  lengua_senas: 'Lengua de señas',
  ampliado: 'Ampliado',
};

export const TIPOS_RECURSO_LABELS: Record<TipoRecurso, string> = {
  material_fisico: 'Material físico',
  recurso_digital: 'Recurso digital',
  herramienta_tecnologica: 'Herramienta tecnológica',
  espacio_fisico: 'Espacio físico',
  recurso_humano: 'Recurso humano',
};

export const TIPOS_ACTIVIDAD_LABELS: Record<TipoActividad, string> = {
  individual: 'Individual',
  grupal: 'Grupal',
  plenaria: 'Plenaria',
  practica: 'Práctica',
  teorica: 'Teórica',
  evaluativa: 'Evaluativa',
  ludica: 'Lúdica',
};

export const TIPOS_EVALUACION_LABELS: Record<TipoEvaluacion, string> = {
  diagnostica: 'Diagnóstica',
  formativa: 'Formativa',
  sumativa: 'Sumativa',
  autoevaluacion: 'Autoevaluación',
  coevaluacion: 'Coevaluación',
  heteroevaluacion: 'Heteroevaluación',
};

// --- Pasos del wizard ---

export interface PasoWizard {
  titulo: string;
  descripcion: string;
}

/** Los 7 pasos del wizard (spec .kiro + extensiones acordadas). */
export const PASOS_WIZARD: PasoWizard[] = [
  {
    titulo: 'Información básica',
    descripcion: 'Datos de la clase, objetivo flexible y referentes curriculares (EBC/DBA).',
  },
  {
    titulo: 'Perfiles de estudiantes',
    descripcion: 'Categorías inclusivas, barreras y ajustes razonables (perfiles anónimos).',
  },
  { titulo: 'Inicio — Exploración', descripcion: 'Actividades de exploración y motivación.' },
  {
    titulo: 'Desarrollo — Estructuración y Práctica',
    descripcion: 'Presentación de conceptos y práctica guiada/autónoma.',
  },
  {
    titulo: 'Cierre — Transferencia y Valoración',
    descripcion: 'Aplicación a contextos reales y evaluación de lo aprendido.',
  },
  {
    titulo: 'Recursos y Evaluación',
    descripcion: 'Recursos con formatos accesibles y evaluación formativa inclusiva.',
  },
  {
    titulo: 'Validación y Finalización',
    descripcion: 'Validador automático: DUA, barreras y Decreto 1421.',
  },
];

export const TOTAL_PASOS = PASOS_WIZARD.length;