import React, { useState } from 'react';
import { ComplianceReport, DatosWizard } from '../../types';
import { aPayload, requisitosParaFinalizar } from '../../utils/wizardValidation';
import { useValidatePayload } from '../../hooks/useWizard';
import ReporteCumplimiento from '../ReporteCumplimiento';

// =============================================================================
// Paso 7 — Validación y Finalización: el validador automático cruza los
// perfiles del paso 2 con los momentos y recursos (cobertura DUA, atención
// a barreras declaradas, Decreto 1421 y estándares educativos) mediante
// POST /validation/validate-payload. Desde aquí se guarda el borrador o se
// finaliza la planificación (estado finalizado).
// =============================================================================

interface PasoValidacionProps {
  datos: DatosWizard;
  onGuardarBorrador: () => void;
  onFinalizar: () => void;
  guardando: boolean;
  finalizando: boolean;
  errorAccion: string | null;
}

const PasoValidacion: React.FC<PasoValidacionProps> = ({
  datos,
  onGuardarBorrador,
  onFinalizar,
  guardando,
  finalizando,
  errorAccion,
}) => {
  const validar = useValidatePayload();
  const [report, setReport] = useState<ComplianceReport | null>(null);
  const [errorValidacion, setErrorValidacion] = useState<string | null>(null);
  const [datosValidados, setDatosValidados] = useState<DatosWizard | null>(null);

  const requisitos = requisitosParaFinalizar(datos);
  const todosLosRequisitos = requisitos.every((req) => req.cumple);
  const reporteDesactualizado = report !== null && datosValidados !== datos;

  const ejecutarValidacion = () => {
    validar.mutate(aPayload(datos), {
      onSuccess: (respuesta) => {
        if (respuesta.success && respuesta.report) {
          setReport(respuesta.report);
          setDatosValidados(datos);
          setErrorValidacion(null);
        } else {
          setReport(null);
          setDatosValidados(null);
          setErrorValidacion(
            respuesta.error_message ?? 'La validación no se pudo completar. Revisa los datos.'
          );
        }
      },
      onError: (error) => {
        setReport(null);
        setDatosValidados(null);
        // El backend responde 400 con el mensaje de la regla de negocio
        // violada (p. ej. un momento sin actividades).
        setErrorValidacion(error.message);
      },
    });
  };

  return (
    <div className="space-y-6" data-testid="paso-validacion">
      <div className="bg-primary-50 dark:bg-primary-900/30 border border-primary-200 dark:border-primary-800 rounded-lg p-4">
        <h2 className="text-lg font-semibold text-primary-900 dark:text-primary-300">Validación inclusiva</h2>
        <p className="text-sm text-primary-800 dark:text-primary-300">
          El validador revisa la cobertura de los principios DUA, la atención a las barreras
          declaradas en los perfiles (Decreto 1421 de 2017) y la alineación con los estándares
          educativos. Puedes validar las veces que necesites antes de guardar o finalizar.
        </p>
      </div>

      <div className="flex flex-wrap gap-3">
        <button
          type="button"
          onClick={ejecutarValidacion}
          disabled={validar.isPending}
          className="px-4 py-2 text-sm font-medium text-white bg-primary-600 hover:bg-primary-700 rounded-lg transition-colors disabled:opacity-50"
        >
          {validar.isPending ? 'Validando…' : '🔍 Validar planificación'}
        </button>
      </div>

      {errorValidacion && (
        <div className="bg-white dark:bg-gray-900 p-4 rounded-lg shadow-sm border border-red-200 dark:border-red-800" role="alert">
          <p className="text-sm text-red-700 dark:text-red-400 font-medium mb-1">La validación no pasó:</p>
          <p className="text-sm text-gray-700 dark:text-gray-300">{errorValidacion}</p>
          <p className="text-xs text-gray-500 dark:text-gray-400 mt-2">
            Revisa que cada momento tenga al menos una actividad y que las duraciones sean
            coherentes. Aún puedes guardar un borrador parcial.
          </p>
        </div>
      )}

      {reporteDesactualizado && (
        <p className="text-xs text-amber-700 dark:text-amber-300 bg-amber-50 dark:bg-amber-900/30 border border-amber-200 dark:border-amber-800 rounded-lg p-3">
          Modificaste los datos después de esta validación. Vuelve a validar para obtener un
          reporte actualizado.
        </p>
      )}

      {report && <ReporteCumplimiento report={report} />}

      {/* Requisitos para finalizar (réplica de validar_consistencia) */}
      <div className="border border-gray-200 dark:border-gray-800 rounded-lg p-4">
        <h3 className="text-sm font-semibold text-gray-900 dark:text-gray-100 mb-2">
          Requisitos para finalizar la planificación
        </h3>
        <ul className="space-y-1" aria-label="Requisitos para finalizar">
          {requisitos.map((req) => (
            <li key={req.mensaje} className="flex items-start space-x-2 text-sm">
              <span
                className={`shrink-0 w-5 h-5 rounded-full flex items-center justify-center text-xs font-bold ${
                  req.cumple ? 'bg-green-100 dark:bg-green-900/40 text-green-700 dark:text-green-300' : 'bg-red-100 dark:bg-red-900/40 text-red-700 dark:text-red-400'
                }`}
              >
                {req.cumple ? '✓' : '!'}
              </span>
              <span className={req.cumple ? 'text-gray-600 dark:text-gray-400' : 'text-gray-900 dark:text-gray-100 font-medium'}>
                {req.mensaje}
              </span>
            </li>
          ))}
        </ul>
        {requisitos.length === 0 && (
          <p className="text-sm text-gray-500 dark:text-gray-400">Todos los requisitos cumplidos.</p>
        )}
      </div>

      {errorAccion && (
        <div className="bg-white dark:bg-gray-900 p-4 rounded-lg shadow-sm border border-red-200 dark:border-red-800" role="alert">
          <p className="text-sm text-red-700 dark:text-red-400">{errorAccion}</p>
        </div>
      )}

      <div className="flex flex-wrap gap-3 pt-2">
        <button
          type="button"
          onClick={onGuardarBorrador}
          disabled={guardando || finalizando}
          className="px-4 py-2 text-sm font-medium text-gray-700 dark:text-gray-300 bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-700 rounded-lg transition-colors disabled:opacity-50"
        >
          {guardando ? 'Guardando…' : 'Guardar borrador'}
        </button>
        <button
          type="button"
          onClick={onFinalizar}
          disabled={!todosLosRequisitos || guardando || finalizando}
          title={
            todosLosRequisitos
              ? 'Crea la planificación y la marca como Finalizado.'
              : 'Cumple primero los requisitos para finalizar.'
          }
          className="px-4 py-2 text-sm font-medium text-white bg-green-600 hover:bg-green-700 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {finalizando ? 'Finalizando…' : 'Finalizar planificación'}
        </button>
      </div>
      <p className="text-xs text-gray-500 dark:text-gray-400">
        «Guardar borrador» crea la planificación en estado <strong>borrador</strong> (puedes
        seguir editándola después). «Finalizar» la crea y la marca como{' '}
        <strong>finalizado</strong>.
      </p>
    </div>
  );
};

export default PasoValidacion;