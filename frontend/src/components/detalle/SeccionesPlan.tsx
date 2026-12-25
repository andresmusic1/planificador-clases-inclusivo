import React from 'react';
import { Actividad, MomentoClase, Planificacion, PrincipioDUA } from '../../types';
import {
  CATEGORIAS_PERFIL_INFO,
  FASES_MEN_INFO,
  FASES_MEN_POR_MOMENTO,
  FORMATOS_ACCESIBLE_LABELS,
  MOMENTOS_INFO,
  OPCIONES_DUA_LABELS,
  TIPOS_ACTIVIDAD_LABELS,
  TIPOS_EVALUACION_LABELS,
  TIPOS_ESTUDIANTE_LABELS,
  TIPOS_RECURSO_LABELS,
} from '../../utils/wizard';

// =============================================================================
// SeccionesPlan: vista de solo lectura de una planificación completa,
// usada por la página de detalle (/planificacion/:id). Renderiza toda la
// información del wizard: referentes, perfiles inclusivos, momentos con sus
// fases MEN, recursos con formatos accesibles, evaluación y adaptaciones.
// =============================================================================

const Seccion: React.FC<{ titulo: string; children: React.ReactNode }> = ({ titulo, children }) => (
  <section className="bg-white dark:bg-gray-900 rounded-lg shadow-sm border border-gray-200 dark:border-gray-800 p-6 mb-6">
    <h2 className="text-lg font-semibold text-gray-900 dark:text-gray-100 mb-4">{titulo}</h2>
    {children}
  </section>
);

const Chips: React.FC<{ items: string[]; vacio?: string }> = ({ items, vacio = '—' }) =>
  items.length === 0 ? (
    <span className="text-sm text-gray-400 dark:text-gray-500">{vacio}</span>
  ) : (
    <ul className="flex flex-wrap gap-2">
      {items.map((item) => (
        <li
          key={item}
          className="px-2.5 py-1 bg-gray-100 dark:bg-gray-700 text-gray-800 dark:text-gray-200 text-xs rounded-full"
        >
          {item}
        </li>
      ))}
    </ul>
  );

const PrincipiosChips: React.FC<{ principios: PrincipioDUA[] }> = ({ principios }) =>
  principios.length === 0 ? (
    <span className="text-sm text-gray-400 dark:text-gray-500">Sin principios DUA marcados</span>
  ) : (
    <ul className="flex flex-wrap gap-2">
      {principios.map((principio) => (
        <li
          key={principio}
          className="px-2.5 py-1 bg-primary-50 dark:bg-primary-900/30 text-primary-800 dark:text-primary-300 text-xs rounded-full"
        >
          {OPCIONES_DUA_LABELS[principio]}
        </li>
      ))}
    </ul>
  );

const ActividadDetalle: React.FC<{ actividad: Actividad }> = ({ actividad }) => (
  <div className="border border-gray-200 dark:border-gray-800 rounded-lg p-4" data-testid="actividad-detalle">
    <div className="flex items-center justify-between mb-2">
      <h4 className="text-sm font-semibold text-gray-900 dark:text-gray-100">{actividad.nombre}</h4>
      <span className="text-xs text-gray-500 dark:text-gray-400">
        {TIPOS_ACTIVIDAD_LABELS[actividad.tipo_actividad]} · {actividad.duracion_minutos} min
        {actividad.fase_men &&
          ` · ${FASES_MEN_INFO.find((f) => f.value === actividad.fase_men)?.label ?? actividad.fase_men}`}
      </span>
    </div>
    <p className="text-sm text-gray-600 dark:text-gray-400 mb-3">{actividad.descripcion}</p>
    <div className="space-y-2">
      <div>
        <p className="text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">Principios DUA:</p>
        <PrincipiosChips principios={actividad.principios_dua} />
      </div>
      {actividad.recursos.length > 0 && (
        <div>
          <p className="text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">Recursos:</p>
          <Chips items={actividad.recursos} />
        </div>
      )}
      {actividad.adaptaciones.length > 0 && (
        <div>
          <p className="text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">Adaptaciones:</p>
          <ul className="text-sm text-gray-600 dark:text-gray-400 space-y-1">
            {actividad.adaptaciones.map((adaptacion, indice) => (
              <li key={`${adaptacion.descripcion}-${indice}`}>
                • {adaptacion.descripcion}
                {adaptacion.tipo_estudiante && adaptacion.tipo_estudiante !== 'todos' && (
                  <span className="text-xs text-gray-500 dark:text-gray-400"> ({adaptacion.tipo_estudiante})</span>
                )}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  </div>
);

const MomentoDetalle: React.FC<{ momento: MomentoClase }> = ({ momento }) => {
  const info = MOMENTOS_INFO[momento.tipo];
  const fases = FASES_MEN_POR_MOMENTO[momento.tipo];
  return (
    <div className="border border-gray-200 dark:border-gray-800 rounded-lg p-4 mb-4" data-testid={`momento-${momento.tipo}`}>
      <div className="flex items-center justify-between mb-3">
        <div>
          <h3 className="text-base font-semibold text-gray-900 dark:text-gray-100">{info.label}</h3>
          <p className="text-xs text-gray-500 dark:text-gray-400">{info.subtitulo}</p>
        </div>
        <span className="text-sm text-gray-600 dark:text-gray-400">{momento.duracion_minutos} min</span>
      </div>

      <div className="space-y-3 mb-4">
        <div>
          <p className="text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">Objetivos del momento:</p>
          <Chips items={momento.objetivos_momento} />
        </div>
        <div>
          <p className="text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">Principios DUA:</p>
          <PrincipiosChips principios={momento.principios_dua} />
        </div>
        {(momento.ajustes_especificos?.length ?? 0) > 0 && (
          <div>
            <p className="text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">Ajustes específicos:</p>
            <Chips items={momento.ajustes_especificos ?? []} />
          </div>
        )}
        {(momento.retos_enriquecimiento?.length ?? 0) > 0 && (
          <div>
            <p className="text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">
              Retos de enriquecimiento:
            </p>
            <Chips items={momento.retos_enriquecimiento ?? []} />
          </div>
        )}
      </div>

      {fases.map((fase) => {
        const actividades = momento.actividades.filter(
          (actividad) => (actividad.fase_men ?? fases[0]) === fase
        );
        if (actividades.length === 0) return null;
        return (
          <div key={fase} className="mb-3">
            <h4 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              {FASES_MEN_INFO.find((f) => f.value === fase)?.label ?? fase}
            </h4>
            <div className="space-y-2">
              {actividades.map((actividad, indice) => (
                <ActividadDetalle key={`${fase}-${indice}`} actividad={actividad} />
              ))}
            </div>
          </div>
        );
      })}
    </div>
  );
};

const SeccionesPlan: React.FC<{ plan: Planificacion }> = ({ plan }) => (
  <div data-testid="secciones-plan">
    {/* Información básica */}
    <Seccion titulo="Información básica">
      <dl className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
        <div>
          <dt className="text-gray-500 dark:text-gray-400">Área de conocimiento</dt>
          <dd className="font-medium text-gray-900 dark:text-gray-100">{plan.area_conocimiento}</dd>
        </div>
        <div>
          <dt className="text-gray-500 dark:text-gray-400">Grado</dt>
          <dd className="font-medium text-gray-900 dark:text-gray-100">{plan.grado}</dd>
        </div>
        <div>
          <dt className="text-gray-500 dark:text-gray-400">Duración</dt>
          <dd className="font-medium text-gray-900 dark:text-gray-100">{plan.duracion_minutos} minutos</dd>
        </div>
        <div>
          <dt className="text-gray-500 dark:text-gray-400">Creada</dt>
          <dd className="font-medium text-gray-900 dark:text-gray-100">
            {new Date(plan.fecha_creacion).toLocaleDateString('es-CO')}
          </dd>
        </div>
      </dl>
      <div className="mt-4">
        <p className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Objetivo general:</p>
        <p className="text-sm text-gray-600 dark:text-gray-400">{plan.objetivo_general}</p>
      </div>
      <div className="mt-4">
        <p className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Objetivos específicos:</p>
        <Chips items={plan.objetivos_especificos} vacio="Sin objetivos específicos" />
      </div>
    </Seccion>

    {/* Referentes curriculares */}
    {(plan.referentes_curriculares?.length ?? 0) > 0 && (
      <Seccion titulo="Referentes curriculares (EBC / DBA)">
        <div className="space-y-3">
          {plan.referentes_curriculares!.map((referente, indice) => (
            <div
              key={`${referente.codigo ?? 'ref'}-${indice}`}
              className="border border-gray-200 dark:border-gray-800 rounded-lg p-3"
            >
              <div className="flex items-center space-x-2 mb-1">
                <span
                  className={`px-2 py-0.5 text-xs font-medium rounded-full ${
                    referente.tipo_referente === 'dba'
                      ? 'bg-sky-100 dark:bg-sky-900/40 text-sky-800 dark:text-sky-300'
                      : 'bg-indigo-100 dark:bg-indigo-900/40 text-indigo-800 dark:text-indigo-300'
                  }`}
                >
                  {referente.tipo_referente === 'dba' ? 'DBA' : 'EBC'}
                </span>
                <span className="text-sm font-medium text-gray-900 dark:text-gray-100">
                  {referente.area} · Grado {referente.grado}
                  {referente.codigo && ` · ${referente.codigo}`}
                </span>
              </div>
              <p className="text-sm text-gray-600 dark:text-gray-400">{referente.descripcion}</p>
            </div>
          ))}
        </div>
      </Seccion>
    )}

    {/* Perfiles de estudiantes */}
    {(plan.perfiles_estudiantes?.length ?? 0) > 0 && (
      <Seccion titulo="Perfiles de estudiantes (anónimos)">
        <div className="space-y-3">
          {plan.perfiles_estudiantes.map((perfil, indice) => {
            const categoria = CATEGORIAS_PERFIL_INFO.find(
              (item) => item.value === (perfil.categoria ?? 'regular')
            );
            return (
              <div
                key={`perfil-${indice}`}
                className="border border-gray-200 dark:border-gray-800 rounded-lg p-4"
                data-testid="perfil-detalle"
              >
                <div className="flex flex-wrap items-center space-x-2 mb-3">
                  <h3 className="text-sm font-semibold text-gray-900 dark:text-gray-100">
                    Perfil {indice + 1}
                  </h3>
                  {categoria && (
                    <span
                      className={`px-2 py-0.5 text-xs font-medium rounded-full ${categoria.badgeClass}`}
                    >
                      {categoria.label}
                    </span>
                  )}
                  <span className="text-xs text-gray-500 dark:text-gray-400">
                    {TIPOS_ESTUDIANTE_LABELS[perfil.tipo]}
                  </span>
                  {perfil.categoria === 'discapacidad' && perfil.tiene_piar && (
                    <span className="px-2 py-0.5 text-xs font-medium rounded-full bg-purple-100 dark:bg-purple-900/40 text-purple-800 dark:text-purple-300">
                      PIAR
                    </span>
                  )}
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-sm">
                  <div>
                    <p className="text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">Barreras:</p>
                    <Chips items={perfil.barreras ?? []} />
                  </div>
                  <div>
                    <p className="text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">Ajustes razonables:</p>
                    <Chips items={perfil.ajustes_razonables ?? []} />
                  </div>
                  <div>
                    <p className="text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">Fortalezas:</p>
                    <Chips items={perfil.fortalezas} />
                  </div>
                  <div>
                    <p className="text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">Desafíos:</p>
                    <Chips items={perfil.desafios} />
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </Seccion>
    )}

    {/* Momentos de clase */}
    <Seccion titulo="Momentos de clase (secuencia didáctica MEN)">
      {([plan.momento_inicio, plan.momento_desarrollo, plan.momento_cierre].filter(
        (momento): momento is MomentoClase => momento !== null
      )).length === 0 ? (
        <p className="text-sm text-gray-400 dark:text-gray-500">Esta planificación aún no tiene momentos definidos.</p>
      ) : (
        [plan.momento_inicio, plan.momento_desarrollo, plan.momento_cierre]
          .filter((momento): momento is MomentoClase => momento !== null)
          .map((momento) => <MomentoDetalle key={momento.tipo} momento={momento} />)
      )}
    </Seccion>

    {/* Recursos */}
    {(plan.recursos?.length ?? 0) > 0 && (
      <Seccion titulo="Recursos">
        <div className="space-y-2">
          {plan.recursos.map((recurso, indice) => (
            <div
              key={`${recurso.nombre}-${indice}`}
              className="border border-gray-200 dark:border-gray-800 rounded-lg p-3"
            >
              <div className="flex items-center justify-between mb-1">
                <span className="text-sm font-medium text-gray-900 dark:text-gray-100">
                  {recurso.nombre}
                  {recurso.cantidad && recurso.cantidad > 1 && (
                    <span className="text-gray-500 dark:text-gray-400"> ×{recurso.cantidad}</span>
                  )}
                </span>
                <span className="text-xs text-gray-500 dark:text-gray-400">
                  {TIPOS_RECURSO_LABELS[recurso.tipo]}
                </span>
              </div>
              {recurso.descripcion && (
                <p className="text-sm text-gray-600 dark:text-gray-400 mb-2">{recurso.descripcion}</p>
              )}
              {(recurso.formatos_accesibles?.length ?? 0) > 0 && (
                <div>
                  <p className="text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">Formatos accesibles:</p>
                  <Chips
                    items={recurso.formatos_accesibles!.map(
                      (formato) => FORMATOS_ACCESIBLE_LABELS[formato]
                    )}
                  />
                </div>
              )}
            </div>
          ))}
        </div>
      </Seccion>
    )}

    {/* Evaluación */}
    {plan.evaluacion && (
      <Seccion titulo="Evaluación">
        <div className="space-y-3 text-sm">
          <div>
            <p className="text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">Tipo:</p>
            <p className="font-medium text-gray-900 dark:text-gray-100">
              {TIPOS_EVALUACION_LABELS[plan.evaluacion.tipo]}
            </p>
          </div>
          <div>
            <p className="text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">Instrumentos:</p>
            <Chips items={plan.evaluacion.instrumentos} />
          </div>
          <div>
            <p className="text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">
              Adaptaciones a la evaluación:
            </p>
            <Chips items={plan.evaluacion.adaptaciones_evaluacion} />
          </div>
          <div>
            <p className="text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">
              Formas de demostrar el aprendizaje:
            </p>
            <Chips items={plan.evaluacion.formas_demostrar_aprendizaje ?? []} />
          </div>
          {plan.evaluacion.criterios.length > 0 && (
            <div>
              <p className="text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">Criterios:</p>
              <ul className="text-sm text-gray-600 dark:text-gray-400 space-y-1">
                {plan.evaluacion.criterios.map((criterio, indice) => (
                  <li key={`${criterio.descripcion}-${indice}`}>
                    • {criterio.descripcion}
                    {typeof criterio.peso === 'number' && (
                      <span className="text-xs text-gray-500 dark:text-gray-400"> (peso {criterio.peso})</span>
                    )}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </Seccion>
    )}

    {/* Adaptaciones DUA del plan */}
    {(plan.adaptaciones_dua?.length ?? 0) > 0 && (
      <Seccion titulo="Adaptaciones DUA del plan">
        <div className="space-y-3">
          {plan.adaptaciones_dua.map((adaptacion, indice) => (
            <div
              key={`${adaptacion.principio}-${indice}`}
              className="border border-gray-200 dark:border-gray-800 rounded-lg p-3"
            >
              <span className="inline-block px-2 py-0.5 bg-primary-50 dark:bg-primary-900/30 text-primary-800 dark:text-primary-300 text-xs rounded-full mb-2">
                {OPCIONES_DUA_LABELS[adaptacion.principio]}
              </span>
              <p className="text-sm text-gray-700 dark:text-gray-300 mb-2">{adaptacion.descripcion}</p>
              {adaptacion.estudiantes_objetivo.length > 0 && (
                <div className="mb-2">
                  <p className="text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">Estudiantes objetivo:</p>
                  <Chips items={adaptacion.estudiantes_objetivo} />
                </div>
              )}
              {adaptacion.recursos_adicionales.length > 0 && (
                <div>
                  <p className="text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">Recursos adicionales:</p>
                  <Chips items={adaptacion.recursos_adicionales} />
                </div>
              )}
            </div>
          ))}
        </div>
      </Seccion>
    )}

    {/* Cumplimiento normativo */}
    {plan.cumplimiento_normativo && (
      <Seccion titulo="Cumplimiento normativo">
        <ul className="text-sm text-gray-700 dark:text-gray-300 space-y-1">
          <li>
            {plan.cumplimiento_normativo.decreto_1421 ? '✓' : '✗'} Decreto 1421 de 2017
          </li>
          <li>
            {plan.cumplimiento_normativo.estandares_basicos ? '✓' : '✗'} Estándares básicos
          </li>
          <li>{plan.cumplimiento_normativo.dua_completo ? '✓' : '✗'} DUA completo</li>
        </ul>
        {plan.cumplimiento_normativo.observaciones.length > 0 && (
          <div className="mt-3">
            <p className="text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">Observaciones:</p>
            <Chips items={plan.cumplimiento_normativo.observaciones} />
          </div>
        )}
      </Seccion>
    )}
  </div>
);

export default SeccionesPlan;