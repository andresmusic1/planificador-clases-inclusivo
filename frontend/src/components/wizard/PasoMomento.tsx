import React, { useState } from 'react';
import {
  Actividad,
  DatosWizard,
  FaseMEN,
  MomentoClase,
  PrincipioDUA,
  TipoMomento,
} from '../../types';
import {
  FASES_MEN_INFO,
  FASES_MEN_POR_MOMENTO,
  MOMENTOS_INFO,
  OPCIONES_DUA_LABELS,
} from '../../utils/wizard';
import {
  actividadVacia,
  momentoEsCoherente,
  sumarDuracionesActividades,
  TOLERANCIA_MOMENTO,
} from '../../utils/wizardValidation';
import { useSuggestActivities, useSuggestAdaptations } from '../../hooks/useWizard';
import DuaGuidesSelector from './DuaGuidesSelector';
import ListaEtiquetas from './ListaEtiquetas';
import ActividadCard from './ActividadCard';

// =============================================================================
// PasoMomento: editor reutilizable para los pasos 3-5 del wizard (Inicio,
// Desarrollo, Cierre). Cada momento agrupa actividades por fases de la
// secuencia didáctica MEN y ofrece sugerencias de IA (actividades y
// adaptaciones). La duración del momento debe coincidir con la suma de
// actividades (±5 min), igual que la regla estricta del backend.
// =============================================================================

interface PasoMomentoProps {
  tipo: TipoMomento;
  datos: DatosWizard;
  onCambiarMomento: (momento: MomentoClase | null) => void;
}

const inputClass =
  'w-full px-3 py-2 border border-gray-300 dark:border-gray-600 dark:bg-gray-800 dark:text-gray-100 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500';

const momentoVacio = (tipo: TipoMomento): MomentoClase => ({
  tipo,
  duracion_minutos: 0,
  actividades: [],
  principios_dua: [],
  recursos_necesarios: [],
  objetivos_momento: [],
  ajustes_especificos: [],
  retos_enriquecimiento: [],
});

function mapearSugerenciaActividad(
  sugerencia: Record<string, unknown>,
  fase: FaseMEN
): Actividad {
  return {
    nombre: typeof sugerencia.nombre === 'string' ? sugerencia.nombre : 'Actividad sugerida',
    descripcion:
      typeof sugerencia.descripcion === 'string' ? sugerencia.descripcion : '',
    duracion_minutos:
      typeof sugerencia.duracion_minutos === 'number' ? sugerencia.duracion_minutos : 10,
    tipo_actividad: 'grupal',
    fase_men: fase,
    principios_dua: Array.isArray(sugerencia.principios_dua)
      ? (sugerencia.principios_dua as PrincipioDUA[])
      : [],
    adaptaciones: [],
    recursos: Array.isArray(sugerencia.recursos) ? sugerencia.recursos.map(String) : [],
    criterios_evaluacion: [],
  };
}

const PasoMomento: React.FC<PasoMomentoProps> = ({ tipo, datos, onCambiarMomento }) => {
  const momento = datos[
    tipo === 'inicio' ? 'momento_inicio' : tipo === 'desarrollo' ? 'momento_desarrollo' : 'momento_cierre'
  ];
  const info = MOMENTOS_INFO[tipo];
  const fases = FASES_MEN_POR_MOMENTO[tipo];
  const coherente = momentoEsCoherente(momento);
  const sumaActividades = momento ? sumarDuracionesActividades(momento.actividades) : 0;

  const sugerenciasActividades = useSuggestActivities();
  const sugerenciasAdaptaciones = useSuggestAdaptations();
  const [panelIA, setPanelIA] = useState<'actividades' | 'adaptaciones' | null>(null);

  const hayPerfilesInclusivos = datos.perfiles_estudiantes.some(
    (perfil) => perfil.categoria && perfil.categoria !== 'regular'
  );

  const aplicarActividad = (actividad: Actividad) => {
    const base = momento ?? momentoVacio(tipo);
    const actividades = [...base.actividades, actividad];
    onCambiarMomento({
      ...base,
      actividades,
      // Auto-sincroniza la duración para mantener la coherencia ±5 min.
      duracion_minutos: sumarDuracionesActividades(actividades),
    });
  };

  const agregarActividad = (fase: FaseMEN) => aplicarActividad(actividadVacia(fase));

  const actualizarActividad = (indice: number, actividad: Actividad) => {
    if (!momento) return;
    const actividades = momento.actividades.map((item, i) => (i === indice ? actividad : item));
    onCambiarMomento({ ...momento, actividades });
  };

  const eliminarActividad = (indice: number) => {
    if (!momento) return;
    const actividades = momento.actividades.filter((_, i) => i !== indice);
    onCambiarMomento({
      ...momento,
      actividades,
      duracion_minutos: sumarDuracionesActividades(actividades),
    });
  };

  const pedirSugerenciasActividades = () => {
    setPanelIA('actividades');
    sugerenciasActividades.mutate({
      context: {
        area_conocimiento: datos.area_conocimiento,
        tipo_momento: tipo,
        grado: datos.grado,
        objetivo_general: datos.objetivo_general,
        titulo: datos.titulo,
      },
    });
  };

  const pedirSugerenciasAdaptaciones = () => {
    setPanelIA('adaptaciones');
    sugerenciasAdaptaciones.mutate({
      context: { perfiles_estudiantes: datos.perfiles_estudiantes },
    });
  };

  const agregarAdaptacionSugerida = (descripcion: string) => {
    if (!momento) return;
    const actuales = momento.ajustes_especificos ?? [];
    if (actuales.includes(descripcion)) return;
    onCambiarMomento({ ...momento, ajustes_especificos: [...actuales, descripcion] });
  };

  return (
    <div className="space-y-6" data-testid={`paso-momento-${tipo}`}>
      <div className="bg-primary-50 dark:bg-primary-900/30 border border-primary-200 dark:border-primary-800 rounded-lg p-4">
        <h2 className="text-lg font-semibold text-primary-900 dark:text-primary-300">{info.label}</h2>
        <p className="text-sm text-primary-800 dark:text-primary-300">
          Sub-bloques MEN: {info.subtitulo}. {FASES_MEN_INFO.filter((f) => fases.includes(f.value)).map((f) => f.label).join(' → ')}.
        </p>
      </div>

      {/* Barra de IA */}
      <div className="flex flex-wrap items-center gap-3">
        <button
          type="button"
          onClick={pedirSugerenciasActividades}
          disabled={sugerenciasActividades.isPending}
          className="px-4 py-2 text-sm font-medium text-white bg-primary-600 hover:bg-primary-700 rounded-lg transition-colors disabled:opacity-50"
        >
          {sugerenciasActividades.isPending ? 'Sugerendo…' : '✨ Sugerir actividades (IA)'}
        </button>
        <button
          type="button"
          onClick={pedirSugerenciasAdaptaciones}
          disabled={sugerenciasAdaptaciones.isPending || datos.perfiles_estudiantes.length === 0}
          title={
            datos.perfiles_estudiantes.length === 0
              ? 'Agrega perfiles de estudiantes en el paso 2 para pedir adaptaciones.'
              : undefined
          }
          className="px-4 py-2 text-sm font-medium text-primary-700 dark:text-primary-300 bg-primary-50 dark:bg-primary-900/30 hover:bg-primary-100 dark:hover:bg-primary-900/50 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {sugerenciasAdaptaciones.isPending ? 'Sugerendo…' : '✨ Sugerir adaptaciones (IA)'}
        </button>
        {!hayPerfilesInclusivos && datos.perfiles_estudiantes.length > 0 && (
          <span className="text-xs text-gray-500 dark:text-gray-400">
            Consejo: agrega perfiles inclusivos en el paso 2 para adaptaciones más pertinentes.
          </span>
        )}
      </div>

      {/* Resultados de IA */}
      {(sugerenciasActividades.isPending ||
        sugerenciasAdaptaciones.isPending ||
        (panelIA === 'actividades' && sugerenciasActividades.data) ||
        (panelIA === 'adaptaciones' && sugerenciasAdaptaciones.data)) && (
        <div className="border border-primary-200 dark:border-primary-800 bg-primary-50 dark:bg-primary-900/30 rounded-lg p-4" data-testid="panel-ia">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-semibold text-primary-900 dark:text-primary-300">
              {panelIA === 'adaptaciones' ? 'Adaptaciones sugeridas' : 'Actividades sugeridas'}
            </h3>
            <button
              type="button"
              onClick={() => setPanelIA(null)}
              className="text-xs font-medium text-primary-700 dark:text-primary-300 hover:text-primary-800 dark:hover:text-primary-200"
            >
              Cerrar
            </button>
          </div>

          {sugerenciasActividades.error && (
            <p className="text-sm text-red-700 dark:text-red-400">{sugerenciasActividades.error.message}</p>
          )}
          {sugerenciasAdaptaciones.error && (
            <p className="text-sm text-red-700 dark:text-red-400">{sugerenciasAdaptaciones.error.message}</p>
          )}

          {panelIA === 'actividades' && sugerenciasActividades.data && (
            <ul className="space-y-2">
              {sugerenciasActividades.data.suggestions.map((sugerencia, indice) => (
                <li
                  key={`${String(sugerencia.nombre ?? 'sugerencia')}-${indice}`}
                  className="flex items-start justify-between bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-lg p-3"
                >
                  <div>
                    <p className="text-sm font-medium text-gray-900 dark:text-gray-100">
                      {String(sugerencia.nombre ?? 'Actividad sugerida')}
                      {typeof sugerencia.duracion_minutos === 'number' && (
                        <span className="ml-2 text-xs text-gray-500 dark:text-gray-400">
                          {sugerencia.duracion_minutos} min
                        </span>
                      )}
                    </p>
                    <p className="text-sm text-gray-600 dark:text-gray-400">{String(sugerencia.descripcion ?? '')}</p>
                  </div>
                  <button
                    type="button"
                    onClick={() => aplicarActividad(mapearSugerenciaActividad(sugerencia, fases[0]))}
                    className="ml-3 shrink-0 px-3 py-1.5 text-sm font-medium text-primary-700 dark:text-primary-300 bg-primary-50 dark:bg-primary-900/30 hover:bg-primary-100 dark:hover:bg-primary-900/50 rounded-lg transition-colors"
                  >
                    Agregar
                  </button>
                </li>
              ))}
            </ul>
          )}

          {panelIA === 'adaptaciones' && sugerenciasAdaptaciones.data && (
            <ul className="space-y-2">
              {sugerenciasAdaptaciones.data.adaptations.map((adaptacion, indice) => (
                <li
                  key={`${String(adaptacion.descripcion ?? 'adaptacion')}-${indice}`}
                  className="flex items-start justify-between bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-lg p-3"
                >
                  <div>
                    <p className="text-sm text-gray-800 dark:text-gray-200">{String(adaptacion.descripcion ?? '')}</p>
                    {typeof adaptacion.principio_dua === 'string' &&
                      OPCIONES_DUA_LABELS[adaptacion.principio_dua as PrincipioDUA] && (
                        <p className="text-xs text-gray-500 dark:text-gray-400 mt-0.5">
                          DUA: {OPCIONES_DUA_LABELS[adaptacion.principio_dua as PrincipioDUA]}
                        </p>
                      )}
                  </div>
                  <button
                    type="button"
                    onClick={() => agregarAdaptacionSugerida(String(adaptacion.descripcion ?? ''))}
                    disabled={!momento}
                    className="ml-3 shrink-0 px-3 py-1.5 text-sm font-medium text-primary-700 dark:text-primary-300 bg-primary-50 dark:bg-primary-900/30 hover:bg-primary-100 dark:hover:bg-primary-900/50 rounded-lg transition-colors disabled:opacity-50"
                  >
                    Agregar
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}

      {/* Estado vacío del momento */}
      {!momento ? (
        <div className="border border-dashed border-gray-300 dark:border-gray-600 rounded-lg p-6 text-center">
          <p className="text-gray-600 dark:text-gray-400 mb-4">
            Este momento aún no tiene actividades. Agrega la primera para construirlo.
          </p>
          <button
            type="button"
            onClick={() => agregarActividad(fases[0])}
            className="px-4 py-2 text-sm font-medium text-white bg-primary-600 hover:bg-primary-700 rounded-lg transition-colors"
          >
            + Agregar primera actividad
          </button>
        </div>
      ) : (
        <>
          {/* Duración y coherencia */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 items-end">
            <div>
              <label htmlFor={`duracion-${tipo}`} className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                Duración del momento (min)
              </label>
              <input
                id={`duracion-${tipo}`}
                type="number"
                min={1}
                max={240}
                value={momento.duracion_minutos}
                onChange={(event) =>
                  onCambiarMomento({
                    ...momento,
                    duracion_minutos: Number(event.target.value) || 0,
                  })
                }
                className={inputClass}
              />
            </div>
            <div className="md:col-span-2 text-sm">
              {coherente ? (
                <p className="text-green-700 dark:text-green-300 font-medium">
                  ✓ Duración coherente con las actividades ({sumaActividades} min).
                </p>
              ) : (
                <div className="text-red-700 dark:text-red-400">
                  <p className="font-medium">
                    La duración ({momento.duracion_minutos} min) no coincide con la suma de
                    actividades ({sumaActividades} min). Tolerancia: ±{TOLERANCIA_MOMENTO} min.
                  </p>
                  <button
                    type="button"
                    onClick={() => onCambiarMomento({ ...momento, duracion_minutos: sumaActividades })}
                    className="mt-1 text-xs font-medium text-primary-600 dark:text-primary-400 hover:text-primary-700 dark:hover:text-primary-300"
                  >
                    Igualar a la suma de actividades
                  </button>
                </div>
              )}
            </div>
          </div>

          <ListaEtiquetas
            label="Objetivos del momento"
            etiquetas={momento.objetivos_momento}
            onChange={(objetivos_momento) => onCambiarMomento({ ...momento, objetivos_momento })}
            placeholder="Ej.: Activar conocimientos previos sobre…"
            idBase={`objetivos-${tipo}`}
          />

          <DuaGuidesSelector
            value={momento.principios_dua}
            onChange={(principios_dua) => onCambiarMomento({ ...momento, principios_dua })}
            label="Principios DUA aplicados en este momento"
            idBase={`dua-${tipo}`}
          />

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <ListaEtiquetas
              label="Ajustes específicos (opcional)"
              ayuda="Ajustes puntuales para este momento según los perfiles del paso 2."
              etiquetas={momento.ajustes_especificos ?? []}
              onChange={(ajustes_especificos) =>
                onCambiarMomento({ ...momento, ajustes_especificos })
              }
              placeholder="Ej.: Consignas dobles (oral + escrita)…"
              idBase={`ajustes-${tipo}`}
            />
            <ListaEtiquetas
              label="Retos de enriquecimiento (opcional)"
              ayuda="Profundización para capacidades y talentos excepcionales."
              etiquetas={momento.retos_enriquecimiento ?? []}
              onChange={(retos_enriquecimiento) =>
                onCambiarMomento({ ...momento, retos_enriquecimiento })
              }
              placeholder="Ej.: Diseñar una versión del problema más compleja…"
              idBase={`retos-${tipo}`}
            />
          </div>

          {/* Actividades agrupadas por fase MEN */}
          {fases.map((fase) => {
            const faseInfo = FASES_MEN_INFO.find((item) => item.value === fase);
            const indices = momento.actividades
              .map((actividad, indice) => ({ actividad, indice }))
              .filter(({ actividad }) => (actividad.fase_men ?? fases[0]) === fase);
            return (
              <div key={fase} data-testid={`fase-${fase}`}>
                <div className="flex items-center justify-between mb-2">
                  <div>
                    <h3 className="text-sm font-semibold text-gray-900 dark:text-gray-100">
                      {faseInfo?.label ?? fase}
                    </h3>
                    <p className="text-xs text-gray-500 dark:text-gray-400">{faseInfo?.descripcion}</p>
                  </div>
                  <button
                    type="button"
                    onClick={() => agregarActividad(fase)}
                    className="px-3 py-1.5 text-sm font-medium text-primary-700 dark:text-primary-300 bg-primary-50 dark:bg-primary-900/30 hover:bg-primary-100 dark:hover:bg-primary-900/50 rounded-lg transition-colors"
                  >
                    + Actividad de {faseInfo?.label ?? fase}
                  </button>
                </div>
                {indices.length === 0 ? (
                  <p className="text-sm text-gray-400 dark:text-gray-500 border border-dashed border-gray-200 dark:border-gray-800 rounded-lg p-3">
                    Sin actividades en esta fase.
                  </p>
                ) : (
                  <div className="space-y-3">
                    {indices.map(({ actividad, indice }) => (
                      <ActividadCard
                        key={`actividad-${indice}`}
                        actividad={actividad}
                        fases={fases}
                        onChange={(nueva) => actualizarActividad(indice, nueva)}
                        onEliminar={() => eliminarActividad(indice)}
                      />
                    ))}
                  </div>
                )}
              </div>
            );
          })}
        </>
      )}
    </div>
  );
};

export default PasoMomento;