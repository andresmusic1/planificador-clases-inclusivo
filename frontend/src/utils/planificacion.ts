// Utilidades de dominio compartidas por las páginas (estados de
// planificación y formato de fechas). Los estados reales del backend son
// los de EstadoPlanificacion (backend/app/models/enums.py):
// borrador, en_revision, aprobada, archivada, finalizado.

import { EstadoPlanificacion } from '../types';

export interface EstadoInfo {
  value: EstadoPlanificacion;
  label: string;
  badgeClass: string;
}

export const ESTADOS_PLANIFICACION: EstadoInfo[] = [
  {
    value: 'borrador',
    label: 'Borrador',
    badgeClass: 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900/40 dark:text-yellow-300',
  },
  {
    value: 'en_revision',
    label: 'En revisión',
    badgeClass: 'bg-blue-100 text-blue-800 dark:bg-blue-900/40 dark:text-blue-300',
  },
  {
    value: 'aprobada',
    label: 'Aprobada',
    badgeClass: 'bg-green-100 text-green-700 dark:bg-green-900/40 dark:text-green-300',
  },
  {
    value: 'archivada',
    label: 'Archivada',
    badgeClass: 'bg-gray-100 text-gray-600 dark:bg-gray-700 dark:text-gray-300',
  },
  {
    value: 'finalizado',
    label: 'Finalizado',
    badgeClass: 'bg-emerald-100 text-emerald-800 dark:bg-emerald-900/40 dark:text-emerald-300',
  },
];

/** Devuelve la información de display de un estado; desconocidos caen en
 *  "borrador" para no romper el render si el backend añade estados nuevos. */
export const estadoInfo = (estado: EstadoPlanificacion): EstadoInfo =>
  ESTADOS_PLANIFICACION.find((item) => item.value === estado) ?? ESTADOS_PLANIFICACION[0];

/** Formatea una fecha ISO a un formato legible en español; si no es una
 *  fecha válida, devuelve el texto original. */
export const formatFecha = (iso: string): string => {
  const date = new Date(iso);
  return Number.isNaN(date.getTime())
    ? iso
    : date.toLocaleDateString('es-CO', { day: 'numeric', month: 'short', year: 'numeric' });
};