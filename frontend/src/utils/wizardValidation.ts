// =============================================================================
// Utilidades de validación y serialización del wizard de planificación.
// Replica las reglas del backend para guiar al docente en tiempo real:
// - MomentoClase (backend/app/models/class_moment.py): ≥1 actividad y
//   |duracion - Σ(actividades)| ≤ 5 min — SIEMPRE, sin importar el estado.
// - Planificacion.validar_consistencia (lesson_plan.py): para cualquier estado
//   distinto de borrador se exige ≥1 objetivo específico y
//   |duracion_total - Σ(momentos)| ≤ 10 min (tolerancia al finalizar).
// - Restricciones de campo del POST (api_models.py): titulo ≥5,
//   duracion_minutos ≥30, objetivo_general ≥20.
// =============================================================================

import {
  Actividad,
  DatosWizard,
  FaseMEN,
  MomentoClase,
  PlanificacionPayload,
  TipoMomento,
} from '../types';

export const MIN_TITULO = 5;
export const MIN_OBJETIVO_GENERAL = 20;
export const MIN_DURACION_PLAN = 30;
export const TOLERANCIA_MOMENTO = 5;
export const TOLERANCIA_PLAN = 10;

/** Estado inicial vacío del wizard (borrador nuevo). */
export function datosIniciales(): DatosWizard {
  return {
    titulo: '',
    area_conocimiento: '',
    grado: '',
    duracion_minutos: 90,
    objetivo_general: '',
    objetivos_especificos: [],
    referentes_curriculares: [],
    perfiles_estudiantes: [],
    momento_inicio: null,
    momento_desarrollo: null,
    momento_cierre: null,
    recursos: [],
    evaluacion: null,
    adaptaciones_dua: [],
  };
}

/** Clave del campo momento correspondiente a cada tipo. */
export function claveMomento(tipo: TipoMomento): 'momento_inicio' | 'momento_desarrollo' | 'momento_cierre' {
  return tipo === 'inicio'
    ? 'momento_inicio'
    : tipo === 'desarrollo'
      ? 'momento_desarrollo'
      : 'momento_cierre';
}

/** Obtiene el momento de clase de un tipo (o null si aún no se creó). */
export function momentoDe(datos: DatosWizard, tipo: TipoMomento): MomentoClase | null {
  return datos[claveMomento(tipo)];
}

/** Suma las duraciones de las actividades de un momento. */
export function sumarDuracionesActividades(actividades: Actividad[]): number {
  return actividades.reduce((total, act) => total + (act.duracion_minutos || 0), 0);
}

/** Un momento es coherente si tiene ≥1 actividad y su duración coincide
 *  con la suma de actividades (±5 min), igual que el backend. */
export function momentoEsCoherente(momento: MomentoClase | null): boolean {
  if (!momento || momento.actividades.length === 0) return false;
  return (
    Math.abs(momento.duracion_minutos - sumarDuracionesActividades(momento.actividades)) <=
    TOLERANCIA_MOMENTO
  );
}

/** Una actividad es válida según las restricciones del backend (Actividad en
 *  class_moment.py): nombre ≥1, descripción ≥10 y duración 1–180 min. */
export function actividadEsValida(actividad: Actividad): boolean {
  return (
    actividad.nombre.trim().length >= 1 &&
    actividad.descripcion.trim().length >= 10 &&
    actividad.duracion_minutos >= 1 &&
    actividad.duracion_minutos <= 180
  );
}

/** Todas las actividades de un momento son válidas (para el gating). */
function actividadesValidas(momento: MomentoClase | null): boolean {
  return momento !== null && momento.actividades.every(actividadEsValida);
}

/** Actividad por defecto para un momento (la usa el botón «Agregar
 *  actividad» y el mapeo de sugerencias de IA). */
export function actividadVacia(fase: FaseMEN | null = null): Actividad {
  return {
    nombre: '',
    descripcion: '',
    duracion_minutos: 10,
    tipo_actividad: 'grupal',
    fase_men: fase,
    principios_dua: [],
    adaptaciones: [],
    recursos: [],
    criterios_evaluacion: [],
  };
}

/** Indica si un paso del wizard está completo (gating de «Siguiente»).
 *  Los pasos 3-5 (índices 2-4) exigen un momento coherente; el paso 1
 *  (índice 1) exige al menos un perfil inclusivo; el paso de recursos y
 *  evaluación es opcional pero muestra check si algo se registró. */
export function pasoEsCompleto(paso: number, datos: DatosWizard): boolean {
  switch (paso) {
    case 0:
      return (
        datos.titulo.trim().length >= MIN_TITULO &&
        datos.area_conocimiento.trim().length > 0 &&
        datos.grado.trim().length > 0 &&
        datos.objetivo_general.trim().length >= MIN_OBJETIVO_GENERAL &&
        datos.duracion_minutos >= MIN_DURACION_PLAN
      );
    case 1:
      return datos.perfiles_estudiantes.length > 0;
    case 2:
      return actividadesValidas(datos.momento_inicio) && momentoEsCoherente(datos.momento_inicio);
    case 3:
      return (
        actividadesValidas(datos.momento_desarrollo) &&
        momentoEsCoherente(datos.momento_desarrollo)
      );
    case 4:
      return actividadesValidas(datos.momento_cierre) && momentoEsCoherente(datos.momento_cierre);
    case 5:
      return datos.recursos.length > 0 || datos.evaluacion !== null;
    default:
      return true;
  }
}

/** Mensaje de ayuda cuando un paso no está completo (null si lo está). */
export function mensajePasoIncompleto(paso: number, datos: DatosWizard): string | null {
  if (pasoEsCompleto(paso, datos)) return null;
  switch (paso) {
    case 0:
      return `Completa la información básica: título (≥${MIN_TITULO} caracteres), área, grado, objetivo general (≥${MIN_OBJETIVO_GENERAL} caracteres) y duración (≥${MIN_DURACION_PLAN} minutos).`;
    case 1:
      return 'Agrega al menos un perfil de estudiante para continuar.';
    case 2:
    case 3:
    case 4: {
      const momento = momentoDe(datos, paso === 2 ? 'inicio' : paso === 3 ? 'desarrollo' : 'cierre');
      if (!momento || momento.actividades.length === 0) {
        return 'Este momento necesita al menos una actividad.';
      }
      const actividadesInvalidas = momento.actividades.filter((a) => !actividadEsValida(a));
      if (actividadesInvalidas.length > 0) {
        return 'Hay actividades incompletas: cada actividad necesita nombre, descripción (≥10 caracteres) y duración entre 1 y 180 minutos.';
      }
      return `La duración del momento (${momento.duracion_minutos} min) debe coincidir con la suma de sus actividades (${sumarDuracionesActividades(momento.actividades)} min) ±${TOLERANCIA_MOMENTO} min.`;
    }
    default:
      return null;
  }
}

export interface RequisitoFinalizar {
  cumple: boolean;
  mensaje: string;
}

/** Requisitos para pasar la planificación a estado finalizado (réplica de
 *  Planificacion.validar_consistencia + reglas estrictas de MomentoClase). */
export function requisitosParaFinalizar(datos: DatosWizard): RequisitoFinalizar[] {
  const requisitos: RequisitoFinalizar[] = [
    {
      cumple: datos.objetivos_especificos.length > 0,
      mensaje: 'Agrega al menos un objetivo específico (paso 1).',
    },
  ];

  const momentos = [datos.momento_inicio, datos.momento_desarrollo, datos.momento_cierre].filter(
    (m): m is MomentoClase => m !== null
  );

  for (const momento of momentos) {
    const actividadesOk = momento.actividades.every(actividadEsValida);
    requisitos.push({
      cumple: momentoEsCoherente(momento) && actividadesOk,
      mensaje: `El momento «${momento.tipo}» debe tener al menos una actividad completa (nombre, descripción ≥10 caracteres, duración 1–180 min) y su duración debe coincidir con la suma de actividades (±${TOLERANCIA_MOMENTO} min).`,
    });
  }

  if (momentos.length > 0) {
    const sumaMomentos = momentos.reduce((total, m) => total + m.duracion_minutos, 0);
    requisitos.push({
      cumple: Math.abs(datos.duracion_minutos - sumaMomentos) <= TOLERANCIA_PLAN,
      mensaje: `La duración total (${datos.duracion_minutos} min) debe coincidir con la suma de momentos (${sumaMomentos} min) ±${TOLERANCIA_PLAN} min.`,
    });
  }

  return requisitos;
}

/** Convierte los datos del wizard al cuerpo de POST/PUT /planificaciones.
 *  La forma satisface también PlanificacionPayload (validate-payload). */
export function aPayload(datos: DatosWizard): PlanificacionPayload {
  return {
    titulo: datos.titulo.trim(),
    area_conocimiento: datos.area_conocimiento.trim(),
    grado: datos.grado.trim(),
    duracion_minutos: datos.duracion_minutos,
    objetivo_general: datos.objetivo_general.trim(),
    objetivos_especificos: datos.objetivos_especificos,
    referentes_curriculares: datos.referentes_curriculares,
    perfiles_estudiantes: datos.perfiles_estudiantes,
    momento_inicio: datos.momento_inicio,
    momento_desarrollo: datos.momento_desarrollo,
    momento_cierre: datos.momento_cierre,
    recursos: datos.recursos,
    // Se descartan los criterios sin descripción (filas vacías del editor).
    evaluacion: datos.evaluacion
      ? {
          ...datos.evaluacion,
          criterios: datos.evaluacion.criterios.filter(
            (criterio) => criterio.descripcion.trim().length > 0
          ),
        }
      : null,
    adaptaciones_dua: datos.adaptaciones_dua,
  };
}