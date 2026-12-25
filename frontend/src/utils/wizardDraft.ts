// =============================================================================
// Autoguardado del wizard en localStorage: el borrador sobrevive a recargas
// y navegación, con opciones de restaurar o descartar al abrir el wizard.
// La clave del borrador es única por usuario-dispositivo; al guardar (POST)
// o finalizar la planificación, el borrador se descarta.
// =============================================================================

import { DatosWizard } from '../types';

export const WIZARD_DRAFT_KEY = 'wizard_planificacion_borrador';

/** Versión del formato del borrador: si cambia el esquema de DatosWizard,
 *  los borradores antiguos se descartan automáticamente. */
export const WIZARD_DRAFT_VERSION = 1;

export interface WizardDraft {
  version: number;
  datos: DatosWizard;
  /** Paso (0-based) en el que estaba el docente. */
  pasoActual: number;
  /** Índice máximo alcanzado (navegación libre entre pasos completados). */
  maxPasoAlcanzado: number;
  /** Pasos completados (0-based), marcados con check en el stepper. */
  pasosCompletados: number[];
  /** ISO timestamp del último autoguardado. */
  guardadoEn: string;
}

/** Guarda el borrador. Silencia errores de almacenamiento (p. ej. modo
 *  privado o cuota llena): el autoguardado nunca debe romper el wizard. */
export function saveDraft(draft: Omit<WizardDraft, 'version' | 'guardadoEn'>): void {
  try {
    const draftCompleto: WizardDraft = {
      ...draft,
      version: WIZARD_DRAFT_VERSION,
      guardadoEn: new Date().toISOString(),
    };
    localStorage.setItem(WIZARD_DRAFT_KEY, JSON.stringify(draftCompleto));
  } catch {
    // localStorage no disponible: el autoguardado se omite silenciosamente.
  }
}

/** Lee el borrador guardado; devuelve null si no existe, si la versión no
 *  coincide o si el JSON está corrupto. */
export function loadDraft(): WizardDraft | null {
  try {
    const raw = localStorage.getItem(WIZARD_DRAFT_KEY);
    if (!raw) {
      return null;
    }
    const parsed = JSON.parse(raw) as WizardDraft;
    if (
      !parsed ||
      parsed.version !== WIZARD_DRAFT_VERSION ||
      typeof parsed !== 'object' ||
      !parsed.datos ||
      typeof parsed.datos !== 'object'
    ) {
      return null;
    }
    return parsed;
  } catch {
    return null;
  }
}

/** Descarta el borrador guardado (al guardar/finalizar o al descartarlo). */
export function clearDraft(): void {
  try {
    localStorage.removeItem(WIZARD_DRAFT_KEY);
  } catch {
    // Sin acción: si no se pudo leer, tampoco hay nada que limpiar.
  }
}