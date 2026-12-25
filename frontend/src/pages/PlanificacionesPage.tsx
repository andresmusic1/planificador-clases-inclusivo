import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import Breadcrumbs from '../components/Breadcrumbs';
import {
  useDeletePlanificacion,
  useDuplicatePlanificacion,
  usePlanificaciones,
  useUpdatePlanificacion,
} from '../hooks/usePlanificaciones';
import { EstadoPlanificacion, PlanificacionResumen } from '../types';
import {
  ESTADOS_PLANIFICACION as ESTADOS,
  estadoInfo,
  formatFecha,
} from '../utils/planificacion';

// Los estados reales del backend (EstadoPlanificacion en
// backend/app/models/enums.py): borrador, en_revision, aprobada, archivada,
// finalizado. Se comparten con el Dashboard vía utils/planificacion.

const PAGE_SIZE = 10;

const PlanificacionesPage: React.FC = () => {
  const navigate = useNavigate();

  // --- Filtros (estado local; search se aplica con debounce) ---
  const [search, setSearch] = useState('');
  const [debouncedSearch, setDebouncedSearch] = useState('');
  const [estado, setEstado] = useState<EstadoPlanificacion | ''>('');
  const [area, setArea] = useState('');
  const [grado, setGrado] = useState('');
  const [page, setPage] = useState(1);

  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedSearch(search.trim());
      setPage(1);
    }, 400);
    return () => clearTimeout(timer);
  }, [search]);

  const params = {
    page,
    size: PAGE_SIZE,
    ...(debouncedSearch ? { search: debouncedSearch } : {}),
    ...(estado ? { estado } : {}),
    ...(area.trim() ? { area_conocimiento: area.trim() } : {}),
    ...(grado.trim() ? { grado: grado.trim() } : {}),
  };

  const {
    data,
    isLoading,
    isError,
    error,
    isFetching,
    refetch,
  } = usePlanificaciones(params);

  const deletePlanificacion = useDeletePlanificacion();
  const duplicatePlanificacion = useDuplicatePlanificacion();
  const updatePlanificacion = useUpdatePlanificacion();

  const mutationError =
    deletePlanificacion.error?.message ??
    duplicatePlanificacion.error?.message ??
    updatePlanificacion.error?.message;

  const handleDelete = (planificacion: PlanificacionResumen) => {
    const confirmed = window.confirm(
      `¿Eliminar la planificación "${planificacion.titulo}"? Esta acción no se puede deshacer.`
    );
    if (!confirmed) return;
    deletePlanificacion.mutate(planificacion.id);
  };

  const handleDuplicate = (planificacion: PlanificacionResumen) => {
    // Sin nuevo_titulo el backend genera "Copia de <título>".
    duplicatePlanificacion.mutate({ id: planificacion.id });
  };

  const handleEstadoChange = (
    planificacion: PlanificacionResumen,
    nuevoEstado: EstadoPlanificacion
  ) => {
    updatePlanificacion.mutate({ id: planificacion.id, data: { estado: nuevoEstado } });
  };

  const hasFilters = Boolean(debouncedSearch || estado || area.trim() || grado.trim());

  const clearFilters = () => {
    setSearch('');
    setDebouncedSearch('');
    setEstado('');
    setArea('');
    setGrado('');
    setPage(1);
  };

  return (
    <div>
      <Breadcrumbs />
      <div className="mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 dark:text-gray-100 mb-2">Mis Planificaciones</h1>
            <p className="text-gray-600 dark:text-gray-400">
              Gestiona todas tus planificaciones de clase en un solo lugar.
            </p>
          </div>
          <button
            type="button"
            onClick={() => navigate('/planificacion/nueva')}
            className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
          >
            Nueva Planificación
          </button>
        </div>
      </div>

      {/* Filtros y búsqueda */}
      <div className="bg-white dark:bg-gray-900 p-6 rounded-lg shadow-sm border border-gray-200 dark:border-gray-800 mb-6">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <label htmlFor="filter-search" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Buscar
            </label>
            <input
              id="filter-search"
              type="text"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Buscar por título o objetivo..."
              className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500 dark:bg-gray-800 dark:text-gray-100"
            />
          </div>
          <div>
            <label htmlFor="filter-area" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Área de Conocimiento
            </label>
            <input
              id="filter-area"
              type="text"
              value={area}
              onChange={(event) => {
                setArea(event.target.value);
                setPage(1);
              }}
              placeholder="Ej.: Matemáticas"
              className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500 dark:bg-gray-800 dark:text-gray-100"
            />
          </div>
          <div>
            <label htmlFor="filter-grado" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Grado
            </label>
            <input
              id="filter-grado"
              type="text"
              value={grado}
              onChange={(event) => {
                setGrado(event.target.value);
                setPage(1);
              }}
              placeholder="Ej.: 5°"
              className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500 dark:bg-gray-800 dark:text-gray-100"
            />
          </div>
          <div>
            <label htmlFor="filter-estado" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Estado
            </label>
            <select
              id="filter-estado"
              value={estado}
              onChange={(event) => {
                setEstado(event.target.value as EstadoPlanificacion | '');
                setPage(1);
              }}
              className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500 dark:bg-gray-800 dark:text-gray-100"
            >
              <option value="">Todos los estados</option>
              {ESTADOS.map((item) => (
                <option key={item.value} value={item.value}>
                  {item.label}
                </option>
              ))}
            </select>
          </div>
        </div>
        {hasFilters && (
          <div className="mt-4">
            <button
              type="button"
              onClick={clearFilters}
              className="text-sm font-medium text-primary-600 dark:text-primary-400 hover:text-primary-700 dark:hover:text-primary-300 transition-colors"
            >
              Limpiar filtros
            </button>
          </div>
        )}
      </div>

      {/* Error de la consulta */}
      {isError && (
        <div className="bg-white dark:bg-gray-900 p-6 rounded-lg shadow-sm border border-red-200 dark:border-red-800 mb-6" role="alert">
          <p className="text-red-700 dark:text-red-400 font-medium mb-2">
            No se pudieron cargar las planificaciones.
          </p>
          <p className="text-sm text-gray-600 dark:text-gray-400 mb-4">{error.message}</p>
          <button
            type="button"
            onClick={() => refetch()}
            className="px-4 py-2 text-sm font-medium text-white bg-primary-600 hover:bg-primary-700 rounded-lg transition-colors"
          >
            Reintentar
          </button>
        </div>
      )}

      {/* Error de mutaciones (eliminar/duplicar/cambiar estado) */}
      {mutationError && (
        <div className="bg-white dark:bg-gray-900 p-4 rounded-lg shadow-sm border border-red-200 dark:border-red-800 mb-6" role="alert">
          <p className="text-sm text-red-700 dark:text-red-400">{mutationError}</p>
        </div>
      )}

      {/* Lista de planificaciones */}
      <div className="bg-white dark:bg-gray-900 rounded-lg shadow-sm border border-gray-200 dark:border-gray-800">
        <div className="px-6 py-4 border-b border-gray-200 dark:border-gray-800">
          <h2 className="text-lg font-semibold text-gray-900 dark:text-gray-100">
            Planificaciones{data ? ` (${data.total})` : ''}
          </h2>
        </div>

        {isLoading ? (
          <div className="p-6 text-gray-600 dark:text-gray-400">Cargando planificaciones…</div>
        ) : data && data.items.length > 0 ? (
          <>
            <div className="divide-y divide-gray-200 dark:divide-gray-800">
              {data.items.map((planificacion) => {
                const info = estadoInfo(planificacion.estado);
                return (
                  <div key={planificacion.id} className="p-6 hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors">
                    <div className="flex items-center justify-between">
                      <div className="flex-1">
                        <div className="flex items-center space-x-3 mb-2">
                          <h3 className="text-lg font-medium text-gray-900 dark:text-gray-100">
                            {/* Enlace a la página de detalle (/planificacion/:id) */}
                            <Link
                              to={`/planificacion/${planificacion.id}`}
                              className="hover:text-primary-700 dark:hover:text-primary-300 transition-colors"
                            >
                              {planificacion.titulo}
                            </Link>
                          </h3>
                          {/* El estado es editable: PUT /planificaciones/{id} */}
                          <select
                            aria-label={`Estado de ${planificacion.titulo}`}
                            value={planificacion.estado}
                            onChange={(event) =>
                              handleEstadoChange(
                                planificacion,
                                event.target.value as EstadoPlanificacion
                              )
                            }
                            disabled={updatePlanificacion.isPending}
                            className={`px-2 py-1 text-xs font-medium rounded-full border-0 cursor-pointer disabled:opacity-50 ${info.badgeClass}`}
                          >
                            {ESTADOS.map((item) => (
                              <option key={item.value} value={item.value}>
                                {item.label}
                              </option>
                            ))}
                          </select>
                        </div>
                        <div className="flex items-center space-x-4 text-sm text-gray-500 dark:text-gray-400 mb-3">
                          <span>{planificacion.area_conocimiento}</span>
                          <span>•</span>
                          <span>Grado {planificacion.grado}</span>
                          <span>•</span>
                          <span>{planificacion.duracion_minutos} minutos</span>
                          <span>•</span>
                          <span>
                            Modificado el {formatFecha(planificacion.fecha_modificacion)}
                          </span>
                        </div>
                        <p className="text-gray-600 dark:text-gray-400 text-sm">{planificacion.objetivo_general}</p>
                      </div>
                      <div className="flex items-center space-x-2 ml-6">
                        <button
                          type="button"
                          onClick={() => handleDuplicate(planificacion)}
                          disabled={duplicatePlanificacion.isPending}
                          title="Duplicar planificación"
                          className="p-2 text-gray-400 dark:text-gray-500 hover:text-gray-600 dark:hover:text-gray-300 transition-colors disabled:opacity-50"
                        >
                          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
                          </svg>
                        </button>
                        <button
                          type="button"
                          onClick={() => handleDelete(planificacion)}
                          disabled={deletePlanificacion.isPending}
                          title="Eliminar planificación"
                          className="p-2 text-gray-400 dark:text-gray-500 hover:text-red-600 dark:hover:text-red-400 transition-colors disabled:opacity-50"
                        >
                          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                          </svg>
                        </button>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Paginación */}
            {data.pages > 1 && (
              <div className="flex items-center justify-between px-6 py-4 border-t border-gray-200 dark:border-gray-800">
                <p className="text-sm text-gray-600 dark:text-gray-400">
                  Página {data.page} de {data.pages} — {data.total} planificaciones
                </p>
                <div className="flex space-x-2">
                  <button
                    type="button"
                    onClick={() => setPage((current) => Math.max(1, current - 1))}
                    disabled={data.page <= 1 || isFetching}
                    className="px-4 py-2 text-sm font-medium text-gray-700 dark:text-gray-200 bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 dark:hover:bg-gray-700 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    Anterior
                  </button>
                  <button
                    type="button"
                    onClick={() => setPage((current) => current + 1)}
                    disabled={data.page >= data.pages || isFetching}
                    className="px-4 py-2 text-sm font-medium text-gray-700 dark:text-gray-200 bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 dark:hover:bg-gray-700 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    Siguiente
                  </button>
                </div>
              </div>
            )}
          </>
        ) : !isError ? (
          <div className="p-6 text-center">
            <p className="text-gray-600 dark:text-gray-400 mb-4">
              {hasFilters
                ? 'No se encontraron planificaciones con los filtros aplicados.'
                : 'Aún no hay planificaciones. Crea la primera para empezar.'}
            </p>
            {hasFilters ? (
              <button
                type="button"
                onClick={clearFilters}
                className="px-4 py-2 text-sm font-medium text-primary-600 dark:text-primary-400 hover:text-primary-700 dark:hover:text-primary-300 transition-colors"
              >
                Limpiar filtros
              </button>
            ) : (
              <button
                type="button"
                onClick={() => navigate('/planificacion/nueva')}
                className="px-4 py-2 text-sm font-medium text-white bg-primary-600 hover:bg-primary-700 rounded-lg transition-colors"
              >
                Nueva Planificación
              </button>
            )}
          </div>
        ) : null}
      </div>
    </div>
  );
};

export default PlanificacionesPage;