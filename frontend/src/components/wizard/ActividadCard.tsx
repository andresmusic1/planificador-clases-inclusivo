import React from 'react';
import { Actividad, FaseMEN, TipoActividad } from '../../types';
import { FASES_MEN_INFO, TIPOS_ACTIVIDAD_LABELS } from '../../utils/wizard';
import DuaGuidesSelector from './DuaGuidesSelector';
import ListaEtiquetas from './ListaEtiquetas';

// =============================================================================
// ActividadCard: editor de una actividad dentro de un momento de clase.
// Incluye la fase de la secuencia didáctica MEN (sub-bloque), los principios
// DUA (selector compacto de guías), recursos y adaptaciones específicas.
// =============================================================================

interface ActividadCardProps {
  actividad: Actividad;
  /** Fases MEN disponibles en este momento (sub-bloques del paso). */
  fases: FaseMEN[];
  onChange: (actividad: Actividad) => void;
  onEliminar: () => void;
}

const inputClass =
  'w-full px-3 py-2 border border-gray-300 dark:border-gray-600 dark:bg-gray-800 dark:text-gray-100 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500';

/** Las adaptaciones se editan como texto simple; se serializan a
 *  Adaptacion[] con tipo_estudiante 'todos' (wizard crea planes nuevos). */
const etiquetasDeAdaptaciones = (actividad: Actividad): string[] =>
  actividad.adaptaciones.map((adaptacion) => adaptacion.descripcion);

const PasoActividadCard: React.FC<ActividadCardProps> = ({
  actividad,
  fases,
  onChange,
  onEliminar,
}) => {
  const nombreInvalido = actividad.nombre.trim().length < 1;
  const descripcionInvalida = actividad.descripcion.trim().length < 10;

  return (
    <div className="border border-gray-200 dark:border-gray-800 rounded-lg p-4 bg-white dark:bg-gray-900" data-testid="actividad-card">
      <div className="flex items-center justify-between mb-3">
        <h4 className="text-sm font-semibold text-gray-900 dark:text-gray-100">
          {actividad.nombre.trim() || 'Nueva actividad'}
        </h4>
        <button
          type="button"
          onClick={onEliminar}
          aria-label={`Eliminar actividad ${actividad.nombre || 'sin nombre'}`}
          className="px-2 py-1 text-sm font-medium text-red-600 dark:text-red-400 hover:text-red-700 dark:hover:text-red-300 transition-colors"
        >
          Eliminar
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-3 mb-3">
        <div>
          <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">Nombre *</label>
          <input
            type="text"
            aria-label="Nombre de la actividad"
            value={actividad.nombre}
            onChange={(event) => onChange({ ...actividad, nombre: event.target.value })}
            placeholder="Ej.: Exploración con material concreto"
            className={inputClass}
          />
          {nombreInvalido && (
            <p className="text-xs text-red-600 dark:text-red-400 mt-1">El nombre es obligatorio.</p>
          )}
        </div>
        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">
              Duración (min) *
            </label>
            <input
              type="number"
              min={1}
              max={180}
              aria-label="Duración de la actividad en minutos"
              value={actividad.duracion_minutos}
              onChange={(event) =>
                onChange({ ...actividad, duracion_minutos: Number(event.target.value) || 0 })
              }
              className={inputClass}
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">Tipo *</label>
            <select
              aria-label="Tipo de actividad"
              value={actividad.tipo_actividad}
              onChange={(event) =>
                onChange({ ...actividad, tipo_actividad: event.target.value as TipoActividad })
              }
              className={inputClass}
            >
              {Object.entries(TIPOS_ACTIVIDAD_LABELS).map(([valor, etiqueta]) => (
                <option key={valor} value={valor}>
                  {etiqueta}
                </option>
              ))}
            </select>
          </div>
        </div>
      </div>

      <div className="mb-3">
        <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">Descripción *</label>
        <textarea
          rows={2}
          aria-label="Descripción de la actividad"
          value={actividad.descripcion}
          onChange={(event) => onChange({ ...actividad, descripcion: event.target.value })}
          placeholder="Describe qué harán los estudiantes y cómo se desarrolla la actividad (≥10 caracteres)."
          className={inputClass}
        />
        {descripcionInvalida && (
          <p className="text-xs text-red-600 dark:text-red-400 mt-1">
            La descripción debe tener al menos 10 caracteres.
          </p>
        )}
      </div>

      <div className="mb-3">
        <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">
          Fase de la secuencia didáctica (MEN)
        </label>
        <select
          aria-label="Fase MEN de la actividad"
          value={actividad.fase_men ?? fases[0] ?? ''}
          onChange={(event) =>
            onChange({ ...actividad, fase_men: event.target.value as FaseMEN })
          }
          className={inputClass}
        >
          {fases.map((fase) => {
            const info = FASES_MEN_INFO.find((item) => item.value === fase);
            return (
              <option key={fase} value={fase}>
                {info?.label ?? fase}
              </option>
            );
          })}
        </select>
      </div>

      <div className="mb-3">
        <DuaGuidesSelector
          value={actividad.principios_dua}
          onChange={(principios_dua) => onChange({ ...actividad, principios_dua })}
          compact
          label="Principios DUA de la actividad"
          idBase={`actividad-dua-${actividad.nombre || 'nueva'}`}
        />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <ListaEtiquetas
          label="Recursos de la actividad"
          etiquetas={actividad.recursos}
          onChange={(recursos) => onChange({ ...actividad, recursos })}
          placeholder="Ej.: Figuras geométricas, hojas de trabajo…"
          idBase={`actividad-recursos-${actividad.nombre || 'nueva'}`}
        />
        <ListaEtiquetas
          label="Adaptaciones específicas"
          ayuda="Ajustes puntuales para esta actividad (se aplican a todos los estudiantes)."
          etiquetas={etiquetasDeAdaptaciones(actividad)}
          onChange={(etiquetas) =>
            onChange({
              ...actividad,
              adaptaciones: etiquetas.map((descripcion) => ({
                descripcion,
                tipo_estudiante: 'todos',
                recursos_adicionales: [],
              })),
            })
          }
          placeholder="Ej.: Instrucciones paso a paso con apoyos visuales…"
          idBase={`actividad-adaptaciones-${actividad.nombre || 'nueva'}`}
        />
      </div>
    </div>
  );
};

export default PasoActividadCard;