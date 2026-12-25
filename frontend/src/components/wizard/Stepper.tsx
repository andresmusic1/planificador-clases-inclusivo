import React from 'react';
import { PASOS_WIZARD, TOTAL_PASOS } from '../../utils/wizard';

// =============================================================================
// Stepper del wizard: los 7 pasos como píldoras navegables. Un paso es
// clicable si el docente ya alcanzó ese punto (navegación libre entre pasos
// completados). El paso actual se resalta; los completados muestran check.
// =============================================================================

interface StepperProps {
  pasoActual: number;
  maxPasoAlcanzado: number;
  pasosCompletados: number[];
  onIrAPaso: (paso: number) => void;
}

const Stepper: React.FC<StepperProps> = ({
  pasoActual,
  maxPasoAlcanzado,
  pasosCompletados,
  onIrAPaso,
}) => (
  <nav aria-label="Pasos de la planificación" className="mb-8">
    <ol className="flex flex-wrap gap-2">
      {PASOS_WIZARD.map((paso, indice) => {
        const esActual = indice === pasoActual;
        const completado = pasosCompletados.includes(indice);
        const alcanzable = indice <= maxPasoAlcanzado;
        const claseBase =
          'flex items-center space-x-2 px-3 py-2 rounded-full text-sm font-medium transition-colors border';
        const claseEstado = esActual
          ? 'bg-primary-600 text-white border-primary-600'
          : completado
            ? 'bg-primary-50 dark:bg-primary-900/30 text-primary-800 dark:text-primary-300 border-primary-300 dark:border-primary-700 hover:bg-primary-100 dark:hover:bg-primary-900/50'
            : alcanzable
              ? 'bg-white dark:bg-gray-900 text-gray-700 dark:text-gray-300 border-gray-300 dark:border-gray-600 hover:bg-gray-50 dark:hover:bg-gray-800'
              : 'bg-gray-50 dark:bg-gray-800 text-gray-400 dark:text-gray-500 border-gray-200 dark:border-gray-800 cursor-not-allowed';
        const circulo = esActual
          ? 'bg-white text-primary-700'
          : completado
            ? 'bg-primary-600 text-white'
            : 'bg-gray-200 dark:bg-gray-700 text-gray-600 dark:text-gray-400';
        return (
          <li key={paso.titulo}>
            <button
              type="button"
              onClick={() => {
                if (alcanzable) onIrAPaso(indice);
              }}
              disabled={!alcanzable}
              aria-current={esActual ? 'step' : undefined}
              title={paso.descripcion}
              className={`${claseBase} ${claseEstado}`}
            >
              <span
                className={`w-6 h-6 shrink-0 rounded-full flex items-center justify-center text-xs font-bold ${circulo}`}
              >
                {completado && !esActual ? '✓' : indice + 1}
              </span>
              <span className="hidden sm:inline">{paso.titulo}</span>
              <span className="sm:hidden">{indice + 1}</span>
            </button>
          </li>
        );
      })}
    </ol>
    <p className="mt-2 text-xs text-gray-500 dark:text-gray-400">
      Paso {pasoActual + 1} de {TOTAL_PASOS}: {PASOS_WIZARD[pasoActual].descripcion}
    </p>
  </nav>
);

export default Stepper;