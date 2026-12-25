import { useMutation } from '@tanstack/react-query';
import { apiService } from '../services/api';
import {
  ActivitySuggestionResponse,
  AdaptationSuggestionResponse,
  PlanificacionPayload,
  ValidationResponse,
} from '../types';

// Hooks del wizard de planificación: validación de borradores no guardados
// (paso 7) y sugerencias de IA (actividades y adaptaciones). Las mutaciones
// de CRUD de planificaciones viven en hooks/usePlanificaciones.

/** POST /validation/validate-payload — valida un borrador del wizard que
 *  aún no está guardado. Devuelve el ValidationResponse con el reporte
 *  completo (DUA, Decreto 1421, estándares). */
export const useValidatePayload = () => {
  return useMutation<ValidationResponse, Error, PlanificacionPayload>({
    mutationFn: (payload) => apiService.validatePlanificacionPayload(payload),
  });
};

/** POST /validation/validate — valida una planificación YA guardada
 *  (por planificacion_id). Lo usa la página de detalle. */
export const useValidarPlanificacion = () => {
  return useMutation<ValidationResponse, Error, string>({
    mutationFn: (planificacionId) =>
      apiService.validatePlanificacion({ planificacion_id: planificacionId }),
  });
};

/** POST /ai/suggest-activities — sugerencias de actividades para un momento.
 *  Sin OPENAI_API_KEY el backend usa el fallback local (reglas DUA). */
export const useSuggestActivities = () => {
  return useMutation<
    ActivitySuggestionResponse,
    Error,
    { context: Record<string, unknown> }
  >({
    mutationFn: ({ context }) => apiService.suggestActivities(context),
  });
};

/** POST /ai/suggest-adaptations — sugerencias de adaptaciones DUA a partir
 *  de los perfiles de estudiantes. Usa el fallback local sin API key. */
export const useSuggestAdaptations = () => {
  return useMutation<
    AdaptationSuggestionResponse,
    Error,
    { context: Record<string, unknown> }
  >({
    mutationFn: ({ context }) => apiService.suggestAdaptations(context),
  });
};