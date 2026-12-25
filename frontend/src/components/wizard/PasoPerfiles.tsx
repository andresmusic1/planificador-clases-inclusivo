import React from 'react';
import { CategoriaPerfil, DatosWizard, PerfilEstudiante, TipoEstudiante } from '../../types';
import { CATEGORIAS_PERFIL_INFO, TIPOS_ESTUDIANTE_LABELS } from '../../utils/wizard';
import ListaEtiquetas from './ListaEtiquetas';

// =============================================================================
// Paso 2 — Perfiles de estudiantes: categorías inclusivas (Decreto 1421 /
// DUA), barreras para el aprendizaje y ajustes razonables. PRIVACIDAD: los
// perfiles son anónimos; no se registran nombres reales de estudiantes.
// =============================================================================

interface PasoPerfilesProps {
  datos: DatosWizard;
  onChange: (parcial: Partial<DatosWizard>) => void;
}

const inputClass =
  'w-full px-3 py-2 border border-gray-300 dark:border-gray-600 dark:bg-gray-800 dark:text-gray-100 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500';

function perfilNuevo(categoria: CategoriaPerfil): PerfilEstudiante {
  return {
    tipo: 'regular',
    categoria,
    barreras: [],
    ajustes_razonables: [],
    tiene_piar: null,
    necesidades_especiales: [],
    adaptaciones_requeridas: [],
    fortalezas: [],
    desafios: [],
    descripcion_adicional: null,
  };
}

const PasoPerfiles: React.FC<PasoPerfilesProps> = ({ datos, onChange }) => {
  const actualizarPerfil = (indice: number, parcial: Partial<PerfilEstudiante>) => {
    onChange({
      perfiles_estudiantes: datos.perfiles_estudiantes.map((perfil, i) =>
        i === indice ? { ...perfil, ...parcial } : perfil
      ),
    });
  };

  const agregarPerfil = (categoria: CategoriaPerfil) => {
    onChange({ perfiles_estudiantes: [...datos.perfiles_estudiantes, perfilNuevo(categoria)] });
  };

  const eliminarPerfil = (indice: number) => {
    onChange({
      perfiles_estudiantes: datos.perfiles_estudiantes.filter((_, i) => i !== indice),
    });
  };

  return (
    <div className="space-y-6">
      <div className="bg-sky-50 dark:bg-sky-900/30 border border-sky-200 dark:border-sky-800 rounded-lg p-4 text-sm text-sky-900 dark:text-sky-300">
        <p className="font-medium mb-1">Perfiles anónimos, por privacidad</p>
        <p>
          Describe características de los estudiantes para planificar ajustes razonables y
          medidas de accesibilidad (Decreto 1421 de 2017). No incluyas nombres reales: usa
          categorías y barreras.
        </p>
      </div>

      <div className="flex flex-wrap gap-2">
        {CATEGORIAS_PERFIL_INFO.map((categoria) => (
          <button
            key={categoria.value}
            type="button"
            onClick={() => agregarPerfil(categoria.value)}
            title={categoria.descripcion}
            className={`px-3 py-2 text-sm font-medium rounded-lg border transition-colors ${categoria.badgeClass} border-transparent hover:opacity-80`}
          >
            + {categoria.label}
          </button>
        ))}
      </div>

      {datos.perfiles_estudiantes.length === 0 ? (
        <p className="text-sm text-gray-500 dark:text-gray-400 border border-dashed border-gray-300 dark:border-gray-600 rounded-lg p-4">
          Aún no hay perfiles. Agrega al menos un perfil para continuar (puedes empezar con
          «Estudiante regular» y completarlo después).
        </p>
      ) : (
        <div className="space-y-4">
          {datos.perfiles_estudiantes.map((perfil, indice) => {
            const categoriaInfo = CATEGORIAS_PERFIL_INFO.find(
              (item) => item.value === (perfil.categoria ?? 'regular')
            );
            return (
              <div
                key={`perfil-${indice}`}
                className="border border-gray-200 dark:border-gray-800 rounded-lg p-4 bg-white dark:bg-gray-900"
                data-testid={`perfil-card-${indice}`}
              >
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center space-x-3">
                    <h3 className="text-sm font-semibold text-gray-900 dark:text-gray-100">
                      Perfil {indice + 1}
                    </h3>
                    {categoriaInfo && (
                      <span
                        className={`px-2 py-1 text-xs font-medium rounded-full ${categoriaInfo.badgeClass}`}
                      >
                        {categoriaInfo.label}
                      </span>
                    )}
                  </div>
                  <button
                    type="button"
                    onClick={() => eliminarPerfil(indice)}
                    aria-label={`Eliminar perfil ${indice + 1}`}
                    className="px-3 py-1 text-sm font-medium text-red-600 dark:text-red-400 hover:text-red-700 dark:hover:text-red-300 transition-colors"
                  >
                    Eliminar
                  </button>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-3 mb-4">
                  <div>
                    <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">
                      Categoría inclusiva
                    </label>
                    <select
                      aria-label={`Categoría del perfil ${indice + 1}`}
                      value={perfil.categoria ?? 'regular'}
                      onChange={(event) =>
                        actualizarPerfil(indice, {
                          categoria: event.target.value as CategoriaPerfil,
                          tiene_piar:
                            event.target.value === 'discapacidad'
                              ? (perfil.tiene_piar ?? null)
                              : null,
                        })
                      }
                      className={inputClass}
                    >
                      {CATEGORIAS_PERFIL_INFO.map((item) => (
                        <option key={item.value} value={item.value}>
                          {item.label}
                        </option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">
                      Tipo de estudiante
                    </label>
                    <select
                      aria-label={`Tipo del perfil ${indice + 1}`}
                      value={perfil.tipo}
                      onChange={(event) =>
                        actualizarPerfil(indice, { tipo: event.target.value as TipoEstudiante })
                      }
                      className={inputClass}
                    >
                      {Object.entries(TIPOS_ESTUDIANTE_LABELS).map(([valor, etiqueta]) => (
                        <option key={valor} value={valor}>
                          {etiqueta}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>

                {perfil.categoria === 'discapacidad' && (
                  <label className="flex items-center space-x-2 mb-4 text-sm text-gray-700 dark:text-gray-300">
                    <input
                      type="checkbox"
                      checked={perfil.tiene_piar === true}
                      onChange={(event) =>
                        actualizarPerfil(indice, { tiene_piar: event.target.checked })
                      }
                      className="rounded border-gray-300 dark:border-gray-600 text-primary-600 focus:ring-primary-500"
                    />
                    <span>
                      Cuenta con PIAR (Plan Individual de Ajustes Razonables — Decreto 1421)
                    </span>
                  </label>
                )}

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <ListaEtiquetas
                    label="Barreras para el aprendizaje y la participación"
                    ayuda="Condiciones del contexto que limitan la participación (no del estudiante)."
                    etiquetas={perfil.barreras ?? []}
                    onChange={(barreras) => actualizarPerfil(indice, { barreras })}
                    placeholder="Ej.: Comunicación no apoya a la participación…"
                    idBase={`perfil-${indice}-barreras`}
                  />
                  <ListaEtiquetas
                    label="Ajustes razonables"
                    ayuda="Ajustes personalizados derivados del Decreto 1421."
                    etiquetas={perfil.ajustes_razonables ?? []}
                    onChange={(ajustes_razonables) =>
                      actualizarPerfil(indice, { ajustes_razonables })
                    }
                    placeholder="Ej.: Tiempo extendido, apoyos visuales…"
                    idBase={`perfil-${indice}-ajustes`}
                  />
                  <ListaEtiquetas
                    label="Fortalezas"
                    etiquetas={perfil.fortalezas}
                    onChange={(fortalezas) => actualizarPerfil(indice, { fortalezas })}
                    placeholder="Ej.: Buen memoria visual…"
                    idBase={`perfil-${indice}-fortalezas`}
                  />
                  <ListaEtiquetas
                    label="Desafíos"
                    etiquetas={perfil.desafios}
                    onChange={(desafios) => actualizarPerfil(indice, { desafios })}
                    placeholder="Ej.: Comprensión lectora…"
                    idBase={`perfil-${indice}-desafios`}
                  />
                  <ListaEtiquetas
                    label="Necesidades especiales"
                    etiquetas={perfil.necesidades_especiales}
                    onChange={(necesidades_especiales) =>
                      actualizarPerfil(indice, { necesidades_especiales })
                    }
                    placeholder="Ej.: Apoyos para atención sostenida…"
                    idBase={`perfil-${indice}-necesidades`}
                  />
                  <ListaEtiquetas
                    label="Adaptaciones requeridas"
                    etiquetas={perfil.adaptaciones_requeridas}
                    onChange={(adaptaciones_requeridas) =>
                      actualizarPerfil(indice, { adaptaciones_requeridas })
                    }
                    placeholder="Ej.: Material en macrotexto…"
                    idBase={`perfil-${indice}-adaptaciones`}
                  />
                </div>

                <div className="mt-4">
                  <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">
                    Descripción adicional (opcional)
                  </label>
                  <textarea
                    rows={2}
                    aria-label={`Descripción adicional del perfil ${indice + 1}`}
                    value={perfil.descripcion_adicional ?? ''}
                    onChange={(event) =>
                      actualizarPerfil(indice, {
                        descripcion_adicional: event.target.value || null,
                      })
                    }
                    className={inputClass}
                  />
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};

export default PasoPerfiles;