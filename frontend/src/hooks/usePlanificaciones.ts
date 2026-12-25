import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { apiService } from '../services/api';
import {
  PaginatedResponse,
  Planificacion,
  PlanificacionCreatePayload,
  PlanificacionResumen,
  PlanificacionStats,
  PlanificacionUpdatePayload,
  PlanificacionesQuery,
} from '../types';

// El listado del backend usa paginación { items, total, page, size, pages }
// y acepta el parámetro `size` (no `limit`), más `estado` como filtro.
export const usePlanificaciones = (params?: PlanificacionesQuery) => {
  return useQuery({
    queryKey: ['planificaciones', 'list', params],
    queryFn: () => apiService.getPlanificaciones(params),
  });
};

export const usePlanificacionStats = () => {
  return useQuery<PlanificacionStats>({
    queryKey: ['planificaciones', 'stats'],
    queryFn: () => apiService.getPlanificacionStats(),
  });
};

export const usePlanificacion = (id: string) => {
  return useQuery<Planificacion>({
    queryKey: ['planificacion', id],
    queryFn: () => apiService.getPlanificacion(id),
    enabled: !!id,
  });
};

export const useCreatePlanificacion = () => {
  const queryClient = useQueryClient();

  return useMutation<PlanificacionResumen, Error, PlanificacionCreatePayload>({
    mutationFn: (payload) => apiService.createPlanificacion(payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['planificaciones'] });
    },
  });
};

export const useUpdatePlanificacion = () => {
  const queryClient = useQueryClient();

  return useMutation<
    PlanificacionResumen,
    Error,
    { id: string; data: PlanificacionUpdatePayload }
  >({
    mutationFn: ({ id, data }) => apiService.updatePlanificacion(id, data),
    onSuccess: (_, { id }) => {
      queryClient.invalidateQueries({ queryKey: ['planificacion', id] });
      queryClient.invalidateQueries({ queryKey: ['planificaciones'] });
    },
  });
};

export const useDeletePlanificacion = () => {
  const queryClient = useQueryClient();

  return useMutation<void, Error, string>({
    mutationFn: (id) => apiService.deletePlanificacion(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['planificaciones'] });
    },
  });
};

export const useDuplicatePlanificacion = () => {
  const queryClient = useQueryClient();

  return useMutation<PlanificacionResumen, Error, { id: string; nuevoTitulo?: string }>({
    mutationFn: ({ id, nuevoTitulo }) => apiService.duplicatePlanificacion(id, nuevoTitulo),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['planificaciones'] });
    },
  });
};

// Reexport del tipo de paginación para comodidad de los consumidores
export type { PaginatedResponse };
