import React, { useState } from 'react';
import { PrincipioDUA } from '../../types';
import { GUIAS_DUA, OPCIONES_DUA_LABELS } from '../../utils/wizard';

// =============================================================================
// DuaGuidesSelector: selección de principios DUA agrupados en las 3 guías
// (Representación, Acción y Expresión, Implicación), 3 opciones cada una.
// Decisión A del diseño: marcar una guía selecciona sus 3 opciones, pero el
// docente puede expandirla y ajustar cada opción individualmente.
// =============================================================================

interface DuaGuidesSelectorProps {
  value: PrincipioDUA[];
  onChange: (next: PrincipioDUA[]) => void;
  /** Modo compacto: chips de guía en una fila + disclosure de opciones. */
  compact?: boolean;
  label?: string;
  idBase: string;
}

const DuaGuidesSelector: React.FC<DuaGuidesSelectorProps> = ({
  value,
  onChange,
  compact = false,
  label = 'Principios DUA aplicados',
  idBase,
}) => {
  const [expandida, setExpandida] = useState<string | null>(null);

  const estaSeleccionado = (principio: PrincipioDUA) => value.includes(principio);

  const toggleOpcion = (principio: PrincipioDUA) => {
    onChange(
      estaSeleccionado(principio)
        ? value.filter((item) => item !== principio)
        : [...value, principio]
    );
  };

  /** Marcar la guía selecciona sus 3 opciones; desmarcarla las quita todas. */
  const toggleGuia = (opciones: PrincipioDUA[]) => {
    const todas = opciones.every(estaSeleccionado);
    if (todas) {
      onChange(value.filter((item) => !opciones.includes(item)));
    } else {
      const nuevas = opciones.filter((item) => !value.includes(item));
      onChange([...value, ...nuevas]);
    }
  };

  const opcionesIndividuales = (guiaId: string) => {
    const guia = GUIAS_DUA.find((item) => item.id === guiaId);
    if (!guia) return null;
    return (
      <div className="mt-2 ml-6 space-y-1">
        {guia.opciones.map((opcion) => (
          <label key={opcion} className="flex items-center space-x-2 text-sm text-gray-700 dark:text-gray-300">
            <input
              type="checkbox"
              checked={estaSeleccionado(opcion)}
              onChange={() => toggleOpcion(opcion)}
              className="rounded border-gray-300 dark:border-gray-600 text-primary-600 focus:ring-primary-500"
            />
            <span>{OPCIONES_DUA_LABELS[opcion]}</span>
          </label>
        ))}
      </div>
    );
  };

  if (compact) {
    return (
      <fieldset>
        <legend className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">{label}</legend>
        <div className="flex flex-wrap gap-2">
          {GUIAS_DUA.map((guia) => {
            const seleccionados = guia.opciones.filter(estaSeleccionado).length;
            const completo = seleccionados === guia.opciones.length;
            const parcial = seleccionados > 0 && !completo;
            return (
              <div key={guia.id} className="inline-flex items-center">
                <button
                  type="button"
                  aria-pressed={completo || parcial}
                  onClick={() => toggleGuia(guia.opciones)}
                  title={guia.descripcion}
                  className={`px-3 py-1.5 text-sm font-medium rounded-l-full border transition-colors ${
                    completo
                      ? 'bg-primary-600 text-white border-primary-600'
                      : parcial
                        ? 'bg-primary-100 dark:bg-primary-900/40 text-primary-800 dark:text-primary-300 border-primary-300 dark:border-primary-700'
                        : 'bg-white dark:bg-gray-900 text-gray-700 dark:text-gray-300 border-gray-300 dark:border-gray-600 hover:bg-gray-50 dark:hover:bg-gray-800'
                  }`}
                >
                  {guia.label}
                  {parcial && <span className="ml-1 text-xs">({seleccionados}/3)</span>}
                </button>
                <button
                  type="button"
                  aria-label={`Ajustar opciones de ${guia.label}`}
                  aria-expanded={expandida === guia.id}
                  onClick={() => setExpandida(expandida === guia.id ? null : guia.id)}
                  className={`px-2 py-1.5 text-sm rounded-r-full border border-l-0 transition-colors ${
                    completo || parcial
                      ? 'bg-primary-600 text-white border-primary-600'
                      : 'bg-white dark:bg-gray-900 text-gray-500 dark:text-gray-400 border-gray-300 dark:border-gray-600 hover:bg-gray-50 dark:hover:bg-gray-800'
                  }`}
                >
                  ▾
                </button>
                {expandida === guia.id && (
                  <div className="absolute z-10 mt-2 p-3 bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-lg shadow-lg">
                    {opcionesIndividuales(guia.id)}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </fieldset>
    );
  }

  return (
    <fieldset>
      <legend className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">{label}</legend>
      <div className="space-y-3">
        {GUIAS_DUA.map((guia) => {
          const seleccionados = guia.opciones.filter(estaSeleccionado).length;
          const completo = seleccionados === guia.opciones.length;
          const parcial = seleccionados > 0 && !completo;
          return (
            <div
              key={guia.id}
              className={`border rounded-lg p-3 transition-colors ${
                completo
                  ? 'border-primary-300 dark:border-primary-700 bg-primary-50 dark:bg-primary-900/30'
                  : parcial
                    ? 'border-primary-200 dark:border-primary-800 bg-white dark:bg-gray-900'
                    : 'border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-900'
              }`}
            >
              <div className="flex items-start justify-between">
                <div>
                  <label className="flex items-center space-x-2 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={completo}
                      ref={(input) => {
                        if (input) input.indeterminate = parcial;
                      }}
                      onChange={() => toggleGuia(guia.opciones)}
                      className="rounded border-gray-300 dark:border-gray-600 text-primary-600 focus:ring-primary-500"
                    />
                    <span className="text-sm font-medium text-gray-900 dark:text-gray-100">{guia.label}</span>
                  </label>
                  <p className="text-xs text-gray-500 dark:text-gray-400 mt-0.5 ml-6">{guia.descripcion}</p>
                </div>
                <button
                  type="button"
                  aria-expanded={expandida === guia.id}
                  onClick={() => setExpandida(expandida === guia.id ? null : guia.id)}
                  className="text-xs font-medium text-primary-600 dark:text-primary-400 hover:text-primary-700 dark:hover:text-primary-300 transition-colors"
                >
                  {expandida === guia.id ? 'Ocultar opciones' : 'Ajustar opciones'}
                </button>
              </div>
              {expandida === guia.id && opcionesIndividuales(guia.id)}
            </div>
          );
        })}
      </div>
    </fieldset>
  );
};

export default DuaGuidesSelector;