import { useQuery } from '@tanstack/react-query';
import { apiService } from '../services/api';
import { ReferenteCatalogo, ReferentesMeta, ReferentesQuery } from '../types';

// Catálogo estático MEN de referentes curriculares (EBC/DBA): el backend lo
// sirve desde memoria (GET /api/v1/referentes), sin paginación ni
// autenticación, y sus datos no cambian durante la sesión — de ahí el
// staleTime Infinity para no repetir peticiones al reabrir el picker.

export const useReferentes = (params?: ReferentesQuery) => {
  return useQuery<ReferenteCatalogo[]>({
    queryKey: ['referentes', 'lista', params],
    queryFn: () => apiService.getReferentes(params),
    staleTime: Infinity,
  });
};

export const useReferentesMeta = () => {
  return useQuery<ReferentesMeta>({
    queryKey: ['referentes', 'meta'],
    queryFn: () => apiService.getReferentesMeta(),
    staleTime: Infinity,
  });
};
