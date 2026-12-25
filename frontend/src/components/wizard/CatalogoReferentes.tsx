import React, { useEffect, useState } from 'react';
import { useReferentes, useReferentesMeta } from '../../hooks/useReferentes';
import { ReferenteCatalogo, ReferenteCurricular, ReferentesQuery } from '../../types';

// =============================================================================
// CatalogoReferentes: picker del catálogo estático MEN (EBC/DBA) para el paso
// 1 del wizard. Permite filtrar por tipo/área/grado/componente y buscar por
// texto; cada resultado se agrega con un clic y presecciona el referente
// curricular (tipo, área, grado, código y descripción). La entrada manual
// sigue disponible como alternativa para referentes fuera del catálogo.
// =============================================================================

interface CatalogoReferentesProps {
  /** Referentes ya agregados a la planificación (para deduplicar). */
  referentesActuales: ReferenteCurricular[];
  onAgregar: (referente: ReferenteCurricular) => void;
}

const selectClass =
  'px-3 py-2 text-sm border border-gray-300 dark:border-gray-600 dark:bg-gray-800 dark:text-gray-100 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500';

/** Convierte una entrada del catálogo en un referente curricular del wizard. */
function aReferente(item: ReferenteCatalogo): ReferenteCurricular {
  return {
    tipo_referente: item.tipo,
    area: item.area,
    grado: item.grado,
    codigo: item.codigo ?? null,
    descripcion: item.descripcion,
  };
}

/** ¿Ya está agregado? Compara área+grado+tipo y código (DBA) o descripción (EBC). */
function yaAgregado(
  item: ReferenteCatalogo,
  referentesActuales: ReferenteCurricular[]
): boolean {
  return referentesActuales.some(
    (r) =>
      r.tipo_referente === item.tipo &&
      r.area === item.area &&
      r.grado === item.grado &&
      (item.codigo ? r.codigo === item.codigo : r.descripcion === item.descripcion)
  );
}

const badgeTipo = (tipo: string): string =>
  tipo === 'dba'
    ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/40 dark:text-emerald-300'
    : 'bg-blue-100 text-blue-700 dark:bg-blue-900/40 dark:text-blue-300';

/** Contenido del panel (solo se monta con el panel abierto, así las queries
 *  del catálogo no se disparan hasta que el docente lo abre). */
const PanelCatalogo: React.FC<CatalogoReferentesProps> = ({
  referentesActuales,
  onAgregar,
}) => {
  const { data: meta } = useReferentesMeta();

  const [tipo, setTipo] = useState('');
  const [area, setArea] = useState('');
  const [grado, setGrado] = useState('');
  const [componente, setComponente] = useState('');
  const [busqueda, setBusqueda] = useState('');
  const [busquedaDebounced, setBusquedaDebounced] = useState('');

  // Búsqueda con debounce para no pedir el catálogo en cada tecla.
  useEffect(() => {
    const timer = setTimeout(() => setBusquedaDebounced(busqueda), 300);
    return () => clearTimeout(timer);
  }, [busqueda]);

  const filtros: ReferentesQuery = {
    tipo: (tipo || undefined) as ReferentesQuery['tipo'],
    area: area || undefined,
    grado: grado || undefined,
    componente: componente || undefined,
    search: busquedaDebounced || undefined,
  };

  const { data: referentes, isLoading, isError } = useReferentes(filtros);

  const componentesArea = area ? meta?.componentes_por_area[area] ?? [] : [];

  const limpiarFiltros = () => {
    setTipo('');
    setArea('');
    setGrado('');
    setComponente('');
    setBusqueda('');
  };

  return (
    <div className="space-y-3 border border-gray-200 dark:border-gray-800 rounded-lg p-4 bg-gray-50 dark:bg-gray-900">
      <div className="grid grid-cols-1 md:grid-cols-4 gap-2">
        <select
          aria-label="Filtrar por tipo de referente"
          value={tipo}
          onChange={(event) => setTipo(event.target.value)}
          className={selectClass}
        >
          <option value="">Todos los tipos</option>
          <option value="ebc">EBC — Estándares Básicos</option>
          <option value="dba">DBA — Derechos de Aprendizaje</option>
        </select>
        <select
          aria-label="Filtrar por área"
          value={area}
          onChange={(event) => {
            setArea(event.target.value);
            setComponente(''); // los componentes dependen del área
          }}
          className={selectClass}
        >
          <option value="">Todas las áreas</option>
          {meta?.areas.map((opcion) => (
            <option key={opcion} value={opcion}>
              {opcion}
            </option>
          ))}
        </select>
        <select
          aria-label="Filtrar por grado"
          value={grado}
          onChange={(event) => setGrado(event.target.value)}
          className={selectClass}
        >
          <option value="">Todos los grados</option>
          {meta?.grados.map((opcion) => (
            <option key={opcion} value={opcion}>
              Grado {opcion}
            </option>
          ))}
        </select>
        {area ? (
          <select
            aria-label="Filtrar por componente"
            value={componente}
            onChange={(event) => setComponente(event.target.value)}
            className={selectClass}
          >
            <option value="">Todos los componentes</option>
            {componentesArea.map((opcion) => (
              <option key={opcion} value={opcion}>
                {opcion}
              </option>
            ))}
          </select>
        ) : (
          <select
            aria-label="Filtrar por componente"
            disabled
            className={selectClass + ' opacity-50 cursor-not-allowed'}
            title="Selecciona primero un área"
          >
            <option value="">Componente (elige un área)</option>
          </select>
        )}
      </div>

      <input
        type="text"
        aria-label="Buscar en el catálogo MEN"
        value={busqueda}
        onChange={(event) => setBusqueda(event.target.value)}
        placeholder="Buscar por texto (ej. fracciones)…"
        className={selectClass + ' w-full'}
      />

      <div className="flex items-center justify-between">
        <p className="text-xs text-gray-500 dark:text-gray-400" role="status">
          {isLoading
            ? 'Buscando en el catálogo…'
            : isError
              ? 'No se pudo cargar el catálogo. Verifica que el backend esté en ejecución.'
              : `${referentes?.length ?? 0} referente${(referentes?.length ?? 0) === 1 ? '' : 's'} encontrado${(referentes?.length ?? 0) === 1 ? '' : 's'}`}
        </p>
        <button
          type="button"
          onClick={limpiarFiltros}
          className="text-xs font-medium text-primary-700 dark:text-primary-300 hover:underline"
        >
          Limpiar filtros
        </button>
      </div>

      {referentes && referentes.length > 0 && (
        <ul className="space-y-2 max-h-96 overflow-y-auto pr-1">
          {referentes.map((item) => {
            const agregado = yaAgregado(item, referentesActuales);
            return (
              <li
                key={`${item.area}-${item.grado}-${item.componente ?? ''}-${item.tipo}-${item.codigo ?? ''}`}
                className="border border-gray-200 dark:border-gray-800 rounded-lg p-3 bg-white dark:bg-gray-800"
              >
                <div className="flex items-start justify-between gap-3">
                  <div className="flex-1 min-w-0">
                    <div className="flex flex-wrap items-center gap-2 mb-1">
                      <span
                        className={`px-2 py-0.5 text-xs font-semibold rounded-full ${badgeTipo(item.tipo)}`}
                      >
                        {item.tipo === 'dba' ? 'DBA' : 'EBC'}
                      </span>
                      {item.codigo && (
                        <span className="text-xs font-mono text-gray-600 dark:text-gray-400">
                          {item.codigo}
                        </span>
                      )}
                      <span className="text-xs text-gray-500 dark:text-gray-400">
                        {item.area} · Grado {item.grado}
                        {item.ciclo ? ` · Ciclo ${item.ciclo}` : ''}
                        {item.componente ? ` · ${item.componente}` : ''}
                      </span>
                    </div>
                    <p className="text-sm text-gray-700 dark:text-gray-300">
                      {item.descripcion}
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={() => onAgregar(aReferente(item))}
                    disabled={agregado}
                    aria-label={
                      agregado
                        ? `Referente ya agregado: ${item.codigo ?? item.descripcion.slice(0, 50)}`
                        : `Agregar referente: ${item.codigo ?? item.descripcion.slice(0, 50)}`
                    }
                    className={`shrink-0 px-3 py-1.5 text-sm font-medium rounded-lg transition-colors ${
                      agregado
                        ? 'text-gray-400 dark:text-gray-500 bg-gray-100 dark:bg-gray-700 cursor-default'
                        : 'text-primary-700 dark:text-primary-300 bg-primary-50 dark:bg-primary-900/30 hover:bg-primary-100 dark:hover:bg-primary-900/50'
                    }`}
                  >
                    {agregado ? 'Agregado ✓' : 'Agregar'}
                  </button>
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
};

const CatalogoReferentes: React.FC<CatalogoReferentesProps> = (props) => {
  const [abierto, setAbierto] = useState(false);

  return (
    <div className="mb-4">
      <button
        type="button"
        onClick={() => setAbierto((valor) => !valor)}
        aria-expanded={abierto}
        className="w-full flex items-center justify-between px-4 py-2.5 text-sm font-medium text-gray-700 dark:text-gray-300 bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors"
      >
        <span>📚 Buscar en el catálogo MEN (EBC / DBA)</span>
        <span aria-hidden="true">{abierto ? '▲' : '▼'}</span>
      </button>
      {abierto && <div className="mt-2"><PanelCatalogo {...props} /></div>}
    </div>
  );
};

export default CatalogoReferentes;
