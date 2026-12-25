import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { apiService } from '../services/api';
import {
  PaginatedResponse,
  PlantillaCreatePayload,
  PlantillaDetalle,
  PlantillaFromPlanificacionPayload,
  PlantillaResumen,
  PlantillaUpdatePayload,
  PlantillasQuery,
} from '../types';

// El listado del backend usa paginación { items, total, page, size, pages }
// y acepta el parámetro `size` (no `limit`), más los filtros tipo,
// etiqueta, area_conocimiento, grado, search y solo_oficiales.
export const usePlantillas = (params?: PlantillasQuery) => {
  return useQuery<PaginatedResponse<PlantillaResumen>>({
    queryKey: ['plantillas', 'list', params],
    queryFn: () => apiService.getPlantillas(params),
  });
};

export const usePlantilla = (id: string) => {
  return useQuery<PlantillaDetalle>({
    queryKey: ['plantilla', id],
    queryFn: () => apiService.getPlantilla(id),
    enabled: !!id,
  });
};

export const useCreatePlantilla = () => {
  const queryClient = useQueryClient();

  return useMutation<PlantillaResumen, Error, PlantillaCreatePayload>({
    mutationFn: (payload) => apiService.createPlantilla(payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['plantillas'] });
    },
  });
};

export const useUpdatePlantilla = () => {
  const queryClient = useQueryClient();

  return useMutation<
    PlantillaResumen,
    Error,
    { id: string; data: PlantillaUpdatePayload }
  >({
    mutationFn: ({ id, data }) => apiService.updatePlantilla(id, data),
    onSuccess: (_, { id }) => {
      queryClient.invalidateQueries({ queryKey: ['plantilla', id] });
      queryClient.invalidateQueries({ queryKey: ['plantillas'] });
    },
  });
};

export const useDeletePlantilla = () => {
  const queryClient = useQueryClient();

  return useMutation<void, Error, string>({
    mutationFn: (id) => apiService.deletePlantilla(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['plantillas'] });
    },
  });
};

export const useCreatePlantillaFromPlanificacion = () => {
  const queryClient = useQueryClient();

  return useMutation<
    PlantillaResumen,
    Error,
    { planificacionId: string; payload: PlantillaFromPlanificacionPayload }
  >({
    mutationFn: ({ planificacionId, payload }) =>
      apiService.createPlantillaFromPlanificacion(planificacionId, payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['plantillas'] });
    },
  });
};

// Reexport del tipo de paginación para comodidad de los consumidores
export type { PaginatedResponse };