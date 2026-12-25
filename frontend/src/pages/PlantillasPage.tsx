import React, { useEffect, useState } from 'react';
import Breadcrumbs from '../components/Breadcrumbs';
import { usePlantillas } from '../hooks/usePlantillas';
import { PlantillaResumen, PlantillasQuery, TipoPlantilla } from '../types';

// Plantillas conectada a la API real (C4):
// GET /plantillas/ con filtros tipo, area_conocimiento, grado, search y
// solo_oficiales, ordenado por popularidad descendente (default del backend)
// y paginación { items, total, page, size, pages }.

// Tipos reales del backend (TipoPlantilla en backend/app/models/enums.py).
const TIPOS: { value: TipoPlantilla; label: string }[] = [
  { value: 'general', label: 'General' },
  { value: 'especifica', label: 'Específica' },
  { value: 'adaptada', label: 'Adaptada' },
  { value: 'proyecto', label: 'Proyecto' },
  { value: 'evaluacion', label: 'Evaluación' },
];

const tipoLabel = (tipo: TipoPlantilla): string =>
  TIPOS.find((item) => item.value === tipo)?.label ?? tipo;

const PAGE_SIZE = 9;

const PlantillasPage: React.FC = () => {
  // --- Filtros (search se aplica con debounce) ---
  const [search, setSearch] = useState('');
  const [debouncedSearch, setDebouncedSearch] = useState('');
  const [area, setArea] = useState('');
  const [grado, setGrado] = useState('');
  const [tipo, setTipo] = useState<TipoPlantilla | ''>('');
  const [soloOficiales, setSoloOficiales] = useState(false);
  const [page, setPage] = useState(1);

  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedSearch(search.trim());
      setPage(1);
    }, 400);
    return () => clearTimeout(timer);
  }, [search]);

  const params: PlantillasQuery = {
    page,
    size: PAGE_SIZE,
    ...(debouncedSearch ? { search: debouncedSearch } : {}),
    ...(area.trim() ? { area_conocimiento: area.trim() } : {}),
    ...(grado.trim() ? { grado: grado.trim() } : {}),
    ...(tipo ? { tipo } : {}),
    ...(soloOficiales ? { solo_oficiales: true } : {}),
  };

  const { data, isLoading, isError, error, isFetching, refetch } = usePlantillas(params);

  const hasFilters = Boolean(
    debouncedSearch || area.trim() || grado.trim() || tipo || soloOficiales
  );

  const clearFilters = () => {
    setSearch('');
    setDebouncedSearch('');
    setArea('');
    setGrado('');
    setTipo('');
    setSoloOficiales(false);
    setPage(1);
  };

  const inputClass =
    'w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500 dark:bg-gray-800 dark:text-gray-100';
  const labelClass = 'block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2';

  return (
    <div>
      <Breadcrumbs />
      <div className="mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 dark:text-gray-100 mb-2">Plantillas</h1>
            <p className="text-gray-600 dark:text-gray-400">
              Explora y utiliza plantillas prediseñadas para acelerar tu planificación.
            </p>
          </div>
        </div>
      </div>

      {/* Filtros */}
      <div className="bg-white dark:bg-gray-900 p-6 rounded-lg shadow-sm border border-gray-200 dark:border-gray-800 mb-6">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
          <div>
            <label htmlFor="filter-search" className={labelClass}>
              Buscar
            </label>
            <input
              id="filter-search"
              type="text"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Nombre, descripción o etiqueta..."
              className={inputClass}
            />
          </div>
          <div>
            <label htmlFor="filter-area" className={labelClass}>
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
              className={inputClass}
            />
          </div>
          <div>
            <label htmlFor="filter-grado" className={labelClass}>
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
              className={inputClass}
            />
          </div>
          <div>
            <label htmlFor="filter-tipo" className={labelClass}>
              Tipo
            </label>
            <select
              id="filter-tipo"
              value={tipo}
              onChange={(event) => {
                setTipo(event.target.value as TipoPlantilla | '');
                setPage(1);
              }}
              className={inputClass}
            >
              <option value="">Todos los tipos</option>
              {TIPOS.map((item) => (
                <option key={item.value} value={item.value}>
                  {item.label}
                </option>
              ))}
            </select>
          </div>
          <div className="flex items-end">
            <label className="flex items-center space-x-2 pb-2 cursor-pointer">
              <input
                type="checkbox"
                checked={soloOficiales}
                onChange={(event) => {
                  setSoloOficiales(event.target.checked);
                  setPage(1);
                }}
                className="w-4 h-4 text-primary-600 border-gray-300 dark:border-gray-600 rounded focus:ring-primary-500 bg-white dark:bg-gray-800"
              />
              <span className="text-sm font-medium text-gray-700 dark:text-gray-300">Solo oficiales</span>
            </label>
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
        <div
          className="bg-white dark:bg-gray-900 p-6 rounded-lg shadow-sm border border-red-200 dark:border-red-800 mb-6"
          role="alert"
        >
          <p className="text-red-700 dark:text-red-400 font-medium mb-2">No se pudieron cargar las plantillas.</p>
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

      {/* Grid de plantillas */}
      <div className="bg-white dark:bg-gray-900 rounded-lg shadow-sm border border-gray-200 dark:border-gray-800">
        <div className="px-6 py-4 border-b border-gray-200 dark:border-gray-800">
          <h2 className="text-lg font-semibold text-gray-900 dark:text-gray-100">
            Plantillas{data ? ` (${data.total})` : ''}
          </h2>
        </div>

        {isLoading ? (
          <div className="p-6 text-gray-600 dark:text-gray-400">Cargando plantillas…</div>
        ) : data && data.items.length > 0 ? (
          <>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 p-6">
              {data.items.map((plantilla: PlantillaResumen) => (
                <div
                  key={plantilla.id}
                  className="border border-gray-200 dark:border-gray-700 rounded-lg p-4 hover:shadow-md transition-shadow"
                >
                  <div className="flex items-center justify-between mb-3">
                    <span className="px-2 py-1 text-xs font-medium text-blue-700 bg-blue-100 dark:bg-blue-900/40 dark:text-blue-300 rounded-full">
                      {plantilla.area_conocimiento}
                    </span>
                    <div className="flex items-center space-x-2">
                      {plantilla.es_oficial && (
                        <span className="px-2 py-1 text-xs font-medium text-primary-700 bg-primary-100 dark:bg-primary-900/40 dark:text-primary-300 rounded-full">
                          Oficial
                        </span>
                      )}
                      <span className="flex items-center text-sm text-gray-600 dark:text-gray-400">
                        <svg
                          className="w-4 h-4 text-yellow-400 fill-current mr-1"
                          viewBox="0 0 20 20"
                        >
                          <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                        </svg>
                        {plantilla.popularidad}
                      </span>
                    </div>
                  </div>

                  <h3 className="font-semibold text-gray-900 dark:text-gray-100 mb-2">{plantilla.nombre}</h3>
                  <p className="text-gray-600 dark:text-gray-400 text-sm mb-4 line-clamp-3">{plantilla.descripcion}</p>

                  {plantilla.etiquetas.length > 0 && (
                    <div className="flex flex-wrap gap-1 mb-4">
                      {plantilla.etiquetas.map((etiqueta) => (
                        <span
                          key={etiqueta}
                          className="px-2 py-0.5 text-xs text-gray-600 dark:text-gray-300 bg-gray-100 dark:bg-gray-800 rounded-full"
                        >
                          {etiqueta}
                        </span>
                      ))}
                    </div>
                  )}

                  <div className="flex items-center justify-between">
                    <span className="px-2 py-1 text-xs font-medium text-green-700 bg-green-100 dark:bg-green-900/40 dark:text-green-300 rounded-full">
                      {tipoLabel(plantilla.tipo)}
                    </span>
                    <span className="text-xs text-gray-500 dark:text-gray-400">Grado {plantilla.grado}</span>
                  </div>
                </div>
              ))}
            </div>

            {/* Paginación */}
            {data.pages > 1 && (
              <div className="flex items-center justify-between px-6 py-4 border-t border-gray-200 dark:border-gray-800">
                <p className="text-sm text-gray-600 dark:text-gray-400">
                  Página {data.page} de {data.pages} — {data.total} plantillas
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
                ? 'No se encontraron plantillas con los filtros aplicados.'
                : 'Aún no hay plantillas disponibles.'}
            </p>
            {hasFilters && (
              <button
                type="button"
                onClick={clearFilters}
                className="px-4 py-2 text-sm font-medium text-primary-600 dark:text-primary-400 hover:text-primary-700 dark:hover:text-primary-300 transition-colors"
              >
                Limpiar filtros
              </button>
            )}
          </div>
        ) : null}
      </div>
    </div>
  );
};

export default PlantillasPage;