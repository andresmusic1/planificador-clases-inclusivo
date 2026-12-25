import React from 'react';
import {
  DatosWizard,
  ReferenteCurricular,
  TipoReferenteCurricular,
} from '../../types';
import { MIN_DURACION_PLAN, MIN_OBJETIVO_GENERAL, MIN_TITULO } from '../../utils/wizardValidation';
import CatalogoReferentes from './CatalogoReferentes';
import ListaEtiquetas from './ListaEtiquetas';

// =============================================================================
// Paso 1 — Información básica: datos de la clase, objetivo flexible y
// referentes curriculares colombianos (EBC/DBA). Los mínimos reflejan las
// restricciones de campo del backend (PlanificacionCreate).
// =============================================================================

interface PasoBasicoProps {
  datos: DatosWizard;
  onChange: (parcial: Partial<DatosWizard>) => void;
}

const inputClass =
  'w-full px-3 py-2 border border-gray-300 dark:border-gray-600 dark:bg-gray-800 dark:text-gray-100 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500';

const PasoBasico: React.FC<PasoBasicoProps> = ({ datos, onChange }) => {
  const actualizarReferente = (indice: number, parcial: Partial<ReferenteCurricular>) => {
    onChange({
      referentes_curriculares: datos.referentes_curriculares.map((ref, i) =>
        i === indice ? { ...ref, ...parcial } : ref
      ),
    });
  };

  const agregarReferente = () => {
    const nuevo: ReferenteCurricular = {
      tipo_referente: 'ebc',
      area: datos.area_conocimiento,
      grado: datos.grado,
      codigo: null,
      descripcion: '',
    };
    onChange({ referentes_curriculares: [...datos.referentes_curriculares, nuevo] });
  };

  // Agrega un referente ya convertido desde el picker del catálogo MEN.
  const agregarDesdeCatalogo = (nuevo: ReferenteCurricular) => {
    onChange({ referentes_curriculares: [...datos.referentes_curriculares, nuevo] });
  };

  const eliminarReferente = (indice: number) => {
    onChange({
      referentes_curriculares: datos.referentes_curriculares.filter((_, i) => i !== indice),
    });
  };

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label htmlFor="wizard-titulo" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
            Título de la clase *
          </label>
          <input
            id="wizard-titulo"
            type="text"
            value={datos.titulo}
            onChange={(event) => onChange({ titulo: event.target.value })}
            placeholder="Ej.: Introducción a las fracciones con material concreto"
            className={inputClass}
          />
          <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">Mínimo {MIN_TITULO} caracteres.</p>
        </div>
        <div>
          <label htmlFor="wizard-area" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
            Área de conocimiento *
          </label>
          <input
            id="wizard-area"
            type="text"
            value={datos.area_conocimiento}
            onChange={(event) => onChange({ area_conocimiento: event.target.value })}
            placeholder="Ej.: Matemáticas"
            className={inputClass}
          />
        </div>
        <div>
          <label htmlFor="wizard-grado" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
            Grado *
          </label>
          <input
            id="wizard-grado"
            type="text"
            value={datos.grado}
            onChange={(event) => onChange({ grado: event.target.value })}
            placeholder="Ej.: 5°"
            className={inputClass}
          />
        </div>
        <div>
          <label htmlFor="wizard-duracion" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
            Duración estimada (minutos) *
          </label>
          <input
            id="wizard-duracion"
            type="number"
            min={MIN_DURACION_PLAN}
            value={datos.duracion_minutos}
            onChange={(event) =>
              onChange({ duracion_minutos: Number(event.target.value) || 0 })
            }
            className={inputClass}
          />
          <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">Mínimo {MIN_DURACION_PLAN} minutos.</p>
        </div>
      </div>

      <div>
        <label htmlFor="wizard-objetivo" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
          Objetivo general *
        </label>
        <textarea
          id="wizard-objetivo"
          rows={3}
          value={datos.objetivo_general}
          onChange={(event) => onChange({ objetivo_general: event.target.value })}
          placeholder="¿Qué aprenderán los estudiantes? Redáctalo de forma flexible y observable."
          className={inputClass}
        />
        <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">Mínimo {MIN_OBJETIVO_GENERAL} caracteres.</p>
      </div>

      <ListaEtiquetas
        label="Objetivos específicos"
        ayuda="Desglosa el objetivo general en objetivos concretos y evaluables."
        etiquetas={datos.objetivos_especificos}
        onChange={(objetivos_especificos) => onChange({ objetivos_especificos })}
        placeholder="Ej.: Identificar la unidad fraccionaria en una figura…"
        idBase="wizard-objetivos-especificos"
      />

      {/* Referentes curriculares EBC/DBA */}
      <div>
        <div className="flex items-center justify-between mb-2">
          <div>
            <h3 className="text-sm font-medium text-gray-700 dark:text-gray-300">Referentes curriculares (EBC / DBA)</h3>
            <p className="text-xs text-gray-500 dark:text-gray-400">
              Estándares Básicos de Competencia o Derechos de Aprendizaje (DBA) asociados a la clase.
              Búscalos en el catálogo MEN o agrégalos manualmente.
            </p>
          </div>
          <button
            type="button"
            onClick={agregarReferente}
            className="px-3 py-2 text-sm font-medium text-primary-700 dark:text-primary-300 bg-primary-50 dark:bg-primary-900/30 hover:bg-primary-100 dark:hover:bg-primary-900/50 rounded-lg transition-colors"
          >
            + Agregar referente
          </button>
        </div>

        <CatalogoReferentes
          referentesActuales={datos.referentes_curriculares}
          onAgregar={agregarDesdeCatalogo}
        />

        {datos.referentes_curriculares.length === 0 ? (
          <p className="text-sm text-gray-500 dark:text-gray-400 border border-dashed border-gray-300 dark:border-gray-600 rounded-lg p-4">
            Aún no agregaste referentes curriculares. Opcional, pero recomendados para la
            alineación curricular.
          </p>
        ) : (
          <div className="space-y-4">
            {datos.referentes_curriculares.map((referente, indice) => (
              <div
                key={`referente-${indice}`}
                className="border border-gray-200 dark:border-gray-800 rounded-lg p-4 bg-gray-50 dark:bg-gray-800"
              >
                <div className="grid grid-cols-1 md:grid-cols-4 gap-3 mb-3">
                  <div>
                    <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">Tipo</label>
                    <select
                      aria-label={`Tipo de referente ${indice + 1}`}
                      value={referente.tipo_referente}
                      onChange={(event) =>
                        actualizarReferente(indice, {
                          tipo_referente: event.target.value as TipoReferenteCurricular,
                        })
                      }
                      className={inputClass}
                    >
                      <option value="ebc">EBC — Estándares Básicos</option>
                      <option value="dba">DBA — Derechos de Aprendizaje</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">Área</label>
                    <input
                      type="text"
                      aria-label={`Área del referente ${indice + 1}`}
                      value={referente.area}
                      onChange={(event) => actualizarReferente(indice, { area: event.target.value })}
                      className={inputClass}
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">Grado</label>
                    <input
                      type="text"
                      aria-label={`Grado del referente ${indice + 1}`}
                      value={referente.grado}
                      onChange={(event) => actualizarReferente(indice, { grado: event.target.value })}
                      className={inputClass}
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">
                      Código (opcional)
                    </label>
                    <input
                      type="text"
                      aria-label={`Código del referente ${indice + 1}`}
                      value={referente.codigo ?? ''}
                      onChange={(event) =>
                        actualizarReferente(indice, { codigo: event.target.value || null })
                      }
                      placeholder="Ej.: P5.MATH.1"
                      className={inputClass}
                    />
                  </div>
                </div>
                <div className="flex items-start space-x-3">
                  <div className="flex-1">
                    <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">
                      Descripción del referente *
                    </label>
                    <textarea
                      rows={2}
                      aria-label={`Descripción del referente ${indice + 1}`}
                      value={referente.descripcion}
                      onChange={(event) =>
                        actualizarReferente(indice, { descripcion: event.target.value })
                      }
                      placeholder="Transcribe o resume el desempeño esperado del EBC/DBA."
                      className={inputClass}
                    />
                  </div>
                  <button
                    type="button"
                    onClick={() => eliminarReferente(indice)}
                    aria-label={`Eliminar referente ${indice + 1}`}
                    className="mt-6 px-3 py-2 text-sm font-medium text-red-600 dark:text-red-400 hover:text-red-700 dark:hover:text-red-300 transition-colors"
                  >
                    Eliminar
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default PasoBasico;