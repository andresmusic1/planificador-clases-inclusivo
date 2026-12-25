import React from 'react';
import {
  AdaptacionDUA,
  CriterioEvaluacion,
  DatosWizard,
  Evaluacion,
  FormatoAccesible,
  PrincipioDUA,
  Recurso,
  TipoEvaluacion,
  TipoRecurso,
} from '../../types';
import {
  FORMATOS_ACCESIBLE_LABELS,
  OPCIONES_DUA_LABELS,
  TIPOS_EVALUACION_LABELS,
  TIPOS_RECURSO_LABELS,
} from '../../utils/wizard';
import ListaEtiquetas from './ListaEtiquetas';

// =============================================================================
// Paso 6 — Recursos y Evaluación: recursos clasificados por formatos
// accesibles, evaluación formativa inclusiva con múltiples formas de
// demostrar el aprendizaje, y adaptaciones DUA generales del plan.
// =============================================================================

interface PasoRecursosEvaluacionProps {
  datos: DatosWizard;
  onChange: (parcial: Partial<DatosWizard>) => void;
}

const inputClass =
  'w-full px-3 py-2 border border-gray-300 dark:border-gray-600 dark:bg-gray-800 dark:text-gray-100 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500';

const FORMATOS: FormatoAccesible[] = [
  'visual',
  'alto_contraste',
  'tactil',
  'auditivo',
  'subtitulado',
  'lectura_facil',
  'lengua_senas',
  'ampliado',
];

const PasoRecursosEvaluacion: React.FC<PasoRecursosEvaluacionProps> = ({ datos, onChange }) => {
  // --- Recursos ---
  const agregarRecurso = () => {
    const nuevo: Recurso = {
      nombre: '',
      tipo: 'material_fisico',
      descripcion: null,
      cantidad: 1,
      disponible: true,
      formatos_accesibles: [],
    };
    onChange({ recursos: [...datos.recursos, nuevo] });
  };

  const actualizarRecurso = (indice: number, parcial: Partial<Recurso>) => {
    onChange({
      recursos: datos.recursos.map((recurso, i) =>
        i === indice ? { ...recurso, ...parcial } : recurso
      ),
    });
  };

  const eliminarRecurso = (indice: number) => {
    onChange({ recursos: datos.recursos.filter((_, i) => i !== indice) });
  };

  const toggleFormato = (indice: number, formato: FormatoAccesible) => {
    const recurso = datos.recursos[indice];
    const actuales = recurso.formatos_accesibles ?? [];
    actualizarRecurso(indice, {
      formatos_accesibles: actuales.includes(formato)
        ? actuales.filter((item) => item !== formato)
        : [...actuales, formato],
    });
  };

  // --- Evaluación ---
  const evaluacionVacia = (): Evaluacion => ({
    tipo: 'formativa',
    criterios: [],
    instrumentos: [],
    adaptaciones_evaluacion: [],
    formas_demostrar_aprendizaje: [],
  });

  const actualizarEvaluacion = (parcial: Partial<Evaluacion>) => {
    onChange({ evaluacion: { ...(datos.evaluacion ?? evaluacionVacia()), ...parcial } });
  };

  // Criterios de evaluación: se captura la lista en una variable local para
  // que los callbacks (closures) no dependan del narrowing de `datos.evaluacion`.
  const criteriosEvaluacion: CriterioEvaluacion[] = datos.evaluacion?.criterios ?? [];

  const actualizarCriterios = (criterios: CriterioEvaluacion[]) => {
    if (!datos.evaluacion) return;
    onChange({ evaluacion: { ...datos.evaluacion, criterios } });
  };

  const agregarCriterio = () => {
    actualizarCriterios([...criteriosEvaluacion, { descripcion: '', peso: 0, indicadores: [] }]);
  };

  // --- Adaptaciones DUA del plan ---
  const agregarAdaptacionDua = () => {
    const nueva: AdaptacionDUA = {
      principio: 'opciones_percepcion',
      descripcion: '',
      estudiantes_objetivo: [],
      recursos_adicionales: [],
    };
    onChange({ adaptaciones_dua: [...datos.adaptaciones_dua, nueva] });
  };

  const actualizarAdaptacionDua = (indice: number, parcial: Partial<AdaptacionDUA>) => {
    onChange({
      adaptaciones_dua: datos.adaptaciones_dua.map((item, i) =>
        i === indice ? { ...item, ...parcial } : item
      ),
    });
  };

  const eliminarAdaptacionDua = (indice: number) => {
    onChange({ adaptaciones_dua: datos.adaptaciones_dua.filter((_, i) => i !== indice) });
  };

  return (
    <div className="space-y-8">
      {/* Sección: Recursos */}
      <section>
        <div className="flex items-center justify-between mb-3">
          <div>
            <h2 className="text-lg font-semibold text-gray-900 dark:text-gray-100">Recursos</h2>
            <p className="text-sm text-gray-500 dark:text-gray-400">
              Marca los formatos accesibles en los que está disponible cada recurso (DUA —
              Representación).
            </p>
          </div>
          <button
            type="button"
            onClick={agregarRecurso}
            className="px-3 py-2 text-sm font-medium text-primary-700 dark:text-primary-300 bg-primary-50 dark:bg-primary-900/30 hover:bg-primary-100 dark:hover:bg-primary-900/50 rounded-lg transition-colors"
          >
            + Agregar recurso
          </button>
        </div>

        {datos.recursos.length === 0 ? (
          <p className="text-sm text-gray-500 dark:text-gray-400 border border-dashed border-gray-300 dark:border-gray-600 rounded-lg p-4">
            Aún no registraste recursos. Opcional para el borrador, recomendado para la clase.
          </p>
        ) : (
          <div className="space-y-4">
            {datos.recursos.map((recurso, indice) => (
              <div
                key={`recurso-${indice}`}
                className="border border-gray-200 dark:border-gray-800 rounded-lg p-4 bg-white dark:bg-gray-900"
                data-testid={`recurso-card-${indice}`}
              >
                <div className="grid grid-cols-1 md:grid-cols-4 gap-3 mb-3">
                  <div className="md:col-span-2">
                    <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">
                      Nombre *
                    </label>
                    <input
                      type="text"
                      aria-label={`Nombre del recurso ${indice + 1}`}
                      value={recurso.nombre}
                      onChange={(event) => actualizarRecurso(indice, { nombre: event.target.value })}
                      placeholder="Ej.: Video explicativo subtitulado"
                      className={inputClass}
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">Tipo</label>
                    <select
                      aria-label={`Tipo del recurso ${indice + 1}`}
                      value={recurso.tipo}
                      onChange={(event) =>
                        actualizarRecurso(indice, { tipo: event.target.value as TipoRecurso })
                      }
                      className={inputClass}
                    >
                      {Object.entries(TIPOS_RECURSO_LABELS).map(([valor, etiqueta]) => (
                        <option key={valor} value={valor}>
                          {etiqueta}
                        </option>
                      ))}
                    </select>
                  </div>
                  <div className="flex items-end space-x-3">
                    <div className="flex-1">
                      <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">
                        Cantidad
                      </label>
                      <input
                        type="number"
                        min={1}
                        aria-label={`Cantidad del recurso ${indice + 1}`}
                        value={recurso.cantidad ?? 1}
                        onChange={(event) =>
                          actualizarRecurso(indice, {
                            cantidad: Number(event.target.value) || 1,
                          })
                        }
                        className={inputClass}
                      />
                    </div>
                    <button
                      type="button"
                      onClick={() => eliminarRecurso(indice)}
                      aria-label={`Eliminar recurso ${indice + 1}`}
                      className="pb-2 text-sm font-medium text-red-600 dark:text-red-400 hover:text-red-700 dark:hover:text-red-300 transition-colors"
                    >
                      Eliminar
                    </button>
                  </div>
                </div>

                <div className="mb-3">
                  <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">
                    Formatos accesibles disponibles
                  </label>
                  <div className="flex flex-wrap gap-2" role="group" aria-label={`Formatos accesibles del recurso ${indice + 1}`}>
                    {FORMATOS.map((formato) => {
                      const seleccionado = (recurso.formatos_accesibles ?? []).includes(formato);
                      return (
                        <button
                          key={formato}
                          type="button"
                          aria-pressed={seleccionado}
                          onClick={() => toggleFormato(indice, formato)}
                          className={`px-3 py-1 text-xs font-medium rounded-full border transition-colors ${
                            seleccionado
                              ? 'bg-primary-600 text-white border-primary-600'
                              : 'bg-white dark:bg-gray-900 text-gray-700 dark:text-gray-300 border-gray-300 dark:border-gray-600 hover:bg-gray-50 dark:hover:bg-gray-800'
                          }`}
                        >
                          {FORMATOS_ACCESIBLE_LABELS[formato]}
                        </button>
                      );
                    })}
                  </div>
                </div>

                <input
                  type="text"
                  aria-label={`Descripción del recurso ${indice + 1}`}
                  value={recurso.descripcion ?? ''}
                  onChange={(event) =>
                    actualizarRecurso(indice, { descripcion: event.target.value || null })
                  }
                  placeholder="Descripción (opcional)"
                  className={inputClass}
                />
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Sección: Evaluación */}
      <section>
        <div className="flex items-center justify-between mb-3">
          <div>
            <h2 className="text-lg font-semibold text-gray-900 dark:text-gray-100">Evaluación</h2>
            <p className="text-sm text-gray-500 dark:text-gray-400">
              Evaluación formativa inclusiva: múltiples formas para que cada estudiante
              demuestre su aprendizaje.
            </p>
          </div>
          {datos.evaluacion ? (
            <button
              type="button"
              onClick={() => onChange({ evaluacion: null })}
              className="px-3 py-2 text-sm font-medium text-red-600 dark:text-red-400 hover:text-red-700 dark:hover:text-red-300 transition-colors"
            >
              Quitar evaluación
            </button>
          ) : (
            <button
              type="button"
              onClick={() => onChange({ evaluacion: evaluacionVacia() })}
              className="px-3 py-2 text-sm font-medium text-primary-700 dark:text-primary-300 bg-primary-50 dark:bg-primary-900/30 hover:bg-primary-100 dark:hover:bg-primary-900/50 rounded-lg transition-colors"
            >
              + Agregar evaluación
            </button>
          )}
        </div>

        {datos.evaluacion ? (
          <div className="border border-gray-200 dark:border-gray-800 rounded-lg p-4 bg-white dark:bg-gray-900 space-y-4" data-testid="evaluacion-card">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">
                  Tipo de evaluación
                </label>
                <select
                  aria-label="Tipo de evaluación"
                  value={datos.evaluacion.tipo}
                  onChange={(event) =>
                    actualizarEvaluacion({ tipo: event.target.value as TipoEvaluacion })
                  }
                  className={inputClass}
                >
                  {Object.entries(TIPOS_EVALUACION_LABELS).map(([valor, etiqueta]) => (
                    <option key={valor} value={valor}>
                      {etiqueta}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            {/* Criterios de evaluación (descripción + peso porcentual) */}
            <div>
              <div className="flex items-center justify-between mb-2">
                <div>
                  <p className="text-xs font-medium text-gray-600 dark:text-gray-400">Criterios de evaluación</p>
                  <p className="text-xs text-gray-500 dark:text-gray-400">
                    Peso porcentual de cada criterio (0–100). Opcional.
                  </p>
                </div>
                <button
                  type="button"
                  onClick={agregarCriterio}
                  className="px-3 py-1.5 text-sm font-medium text-primary-700 dark:text-primary-300 bg-primary-50 dark:bg-primary-900/30 hover:bg-primary-100 dark:hover:bg-primary-900/50 rounded-lg transition-colors"
                >
                  + Agregar criterio
                </button>
              </div>
              {criteriosEvaluacion.length === 0 ? (
                <p className="text-sm text-gray-400 dark:text-gray-500">Sin criterios registrados.</p>
              ) : (
                <div className="space-y-2">
                  {criteriosEvaluacion.map((criterio, indice) => (
                    <div key={`criterio-${indice}`} className="flex items-start space-x-2">
                      <input
                        type="text"
                        aria-label={`Descripción del criterio ${indice + 1}`}
                        value={criterio.descripcion}
                        onChange={(event) =>
                          actualizarCriterios(
                            criteriosEvaluacion.map((item, i) =>
                              i === indice ? { ...item, descripcion: event.target.value } : item
                            )
                          )
                        }
                        placeholder="Ej.: Identifica la unidad fraccionaria en una figura…"
                        className={inputClass}
                      />
                      <input
                        type="number"
                        min={0}
                        max={100}
                        aria-label={`Peso del criterio ${indice + 1} en porcentaje`}
                        value={criterio.peso}
                        onChange={(event) =>
                          actualizarCriterios(
                            criteriosEvaluacion.map((item, i) =>
                              i === indice ? { ...item, peso: Number(event.target.value) || 0 } : item
                            )
                          )
                        }
                        className="w-24 shrink-0 px-3 py-2 border border-gray-300 dark:border-gray-600 dark:bg-gray-800 dark:text-gray-100 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                      />
                      <button
                        type="button"
                        onClick={() =>
                          actualizarCriterios(
                            criteriosEvaluacion.filter((_, i) => i !== indice)
                          )
                        }
                        aria-label={`Eliminar criterio ${indice + 1}`}
                        className="shrink-0 px-2 py-2 text-sm font-medium text-red-600 dark:text-red-400 hover:text-red-700 dark:hover:text-red-300 transition-colors"
                      >
                        Eliminar
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </div>

            <ListaEtiquetas
              label="Instrumentos de evaluación"
              etiquetas={datos.evaluacion.instrumentos}
              onChange={(instrumentos) => actualizarEvaluacion({ instrumentos })}
              placeholder="Ej.: Rúbrica, lista de chequeo, portafolio…"
              idBase="eval-instrumentos"
            />

            <ListaEtiquetas
              label="Adaptaciones a la evaluación"
              ayuda="Ajustes en tiempos, formatos o canales de la evaluación (Decreto 1421)."
              etiquetas={datos.evaluacion.adaptaciones_evaluacion}
              onChange={(adaptaciones_evaluacion) =>
                actualizarEvaluacion({ adaptaciones_evaluacion })
              }
              placeholder="Ej.: Tiempo extendido, evaluación oral alternativa…"
              idBase="eval-adaptaciones"
            />

            <ListaEtiquetas
              label="Formas de demostrar el aprendizaje"
              ayuda="Múltiples medios de acción y expresión (DUA): el estudiante puede elegir cómo evidenciar lo aprendido."
              etiquetas={datos.evaluacion.formas_demostrar_aprendizaje ?? []}
              onChange={(formas_demostrar_aprendizaje) =>
                actualizarEvaluacion({ formas_demostrar_aprendizaje })
              }
              placeholder="Ej.: Explicación oral, dibujo, maqueta, texto escrito…"
              idBase="eval-formas"
            />
          </div>
        ) : (
          <p className="text-sm text-gray-500 dark:text-gray-400 border border-dashed border-gray-300 dark:border-gray-600 rounded-lg p-4">
            Sin evaluación registrada. Opcional para el borrador.
          </p>
        )}
      </section>

      {/* Sección: Adaptaciones DUA del plan */}
      <section>
        <div className="flex items-center justify-between mb-3">
          <div>
            <h2 className="text-lg font-semibold text-gray-900 dark:text-gray-100">Adaptaciones DUA del plan</h2>
            <p className="text-sm text-gray-500 dark:text-gray-400">
              Adaptaciones generales por principio DUA (fortalecen el cumplimiento del
              Decreto 1421).
            </p>
          </div>
          <button
            type="button"
            onClick={agregarAdaptacionDua}
            className="px-3 py-2 text-sm font-medium text-primary-700 dark:text-primary-300 bg-primary-50 dark:bg-primary-900/30 hover:bg-primary-100 dark:hover:bg-primary-900/50 rounded-lg transition-colors"
          >
            + Agregar adaptación DUA
          </button>
        </div>

        {datos.adaptaciones_dua.length === 0 ? (
          <p className="text-sm text-gray-500 dark:text-gray-400 border border-dashed border-gray-300 dark:border-gray-600 rounded-lg p-4">
            Sin adaptaciones DUA generales. Puedes agregarlas según los perfiles del paso 2.
          </p>
        ) : (
          <div className="space-y-4">
            {datos.adaptaciones_dua.map((adaptacion, indice) => (
              <div
                key={`adaptacion-dua-${indice}`}
                className="border border-gray-200 dark:border-gray-800 rounded-lg p-4 bg-white dark:bg-gray-900"
              >
                <div className="flex items-start justify-between mb-3">
                  <div className="flex-1 mr-3">
                    <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">
                      Principio DUA
                    </label>
                    <select
                      aria-label={`Principio DUA de la adaptación ${indice + 1}`}
                      value={adaptacion.principio}
                      onChange={(event) =>
                        actualizarAdaptacionDua(indice, {
                          principio: event.target.value as PrincipioDUA,
                        })
                      }
                      className={inputClass}
                    >
                      {Object.entries(OPCIONES_DUA_LABELS).map(([valor, etiqueta]) => (
                        <option key={valor} value={valor}>
                          {etiqueta}
                        </option>
                      ))}
                    </select>
                  </div>
                  <button
                    type="button"
                    onClick={() => eliminarAdaptacionDua(indice)}
                    aria-label={`Eliminar adaptación DUA ${indice + 1}`}
                    className="mt-6 text-sm font-medium text-red-600 dark:text-red-400 hover:text-red-700 dark:hover:text-red-300 transition-colors"
                  >
                    Eliminar
                  </button>
                </div>
                <textarea
                  rows={2}
                  aria-label={`Descripción de la adaptación DUA ${indice + 1}`}
                  value={adaptacion.descripcion}
                  onChange={(event) =>
                    actualizarAdaptacionDua(indice, { descripcion: event.target.value })
                  }
                  placeholder="Describe la adaptación (≥10 caracteres si la guardas)."
                  className={`${inputClass} mb-3`}
                />
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <ListaEtiquetas
                    label="Estudiantes objetivo"
                    ayuda="Categorías anónimas (ej.: «discapacidad visual»), sin nombres."
                    etiquetas={adaptacion.estudiantes_objetivo}
                    onChange={(estudiantes_objetivo) =>
                      actualizarAdaptacionDua(indice, { estudiantes_objetivo })
                    }
                    placeholder="Ej.: discapacidad visual…"
                    idBase={`adaptacion-dua-${indice}-objetivo`}
                  />
                  <ListaEtiquetas
                    label="Recursos adicionales"
                    etiquetas={adaptacion.recursos_adicionales}
                    onChange={(recursos_adicionales) =>
                      actualizarAdaptacionDua(indice, { recursos_adicionales })
                    }
                    placeholder="Ej.: Lector de pantalla…"
                    idBase={`adaptacion-dua-${indice}-recursos`}
                  />
                </div>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
};

export default PasoRecursosEvaluacion;