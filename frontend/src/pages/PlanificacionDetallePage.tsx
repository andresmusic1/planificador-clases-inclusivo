import React, { useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import Breadcrumbs from '../components/Breadcrumbs';
import SeccionesPlan from '../components/detalle/SeccionesPlan';
import ReporteCumplimiento from '../components/ReporteCumplimiento';
import { usePlanificacion, useUpdatePlanificacion } from '../hooks/usePlanificaciones';
import { useValidarPlanificacion } from '../hooks/useWizard';
import { EstadoPlanificacion } from '../types';
import { ESTADOS_PLANIFICACION, estadoInfo, formatFecha } from '../utils/planificacion';

// =============================================================================
// PlanificacionDetallePage: vista de solo lectura de una planificación
// (/planificacion/:id) con acceso al validador de cumplimiento (POST
// /validation/validate) y cambio de estado (PUT /planificaciones/{id}).
// =============================================================================

const PlanificacionDetallePage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const { data: plan, isLoading, isError, error } = usePlanificacion(id ?? '');
  const actualizarPlanificacion = useUpdatePlanificacion();
  const validar = useValidarPlanificacion();

  const [reporteAbierto, setReporteAbierto] = useState(false);

  // Breadcrumbs explícitos: la generación automática mostraría el id crudo
  // de la URL. El último tramo usa el título cuando la planificación carga.
  const breadcrumbItems = [
    { label: 'Inicio', path: '/' },
    { label: 'Planificaciones', path: '/planificaciones' },
    { label: plan?.titulo ?? 'Detalle de planificación' },
  ];

  if (isLoading) {
    return (
      <div>
        <Breadcrumbs items={breadcrumbItems} />
        <p className="text-gray-600 dark:text-gray-400">Cargando planificación…</p>
      </div>
    );
  }

  if (isError || !plan) {
    return (
      <div>
        <Breadcrumbs items={breadcrumbItems} />
        <div className="bg-white dark:bg-gray-900 p-6 rounded-lg shadow-sm border border-red-200 dark:border-red-800" role="alert">
          <p className="text-red-700 dark:text-red-400 font-medium mb-2">
            No se pudo cargar la planificación.
          </p>
          <p className="text-sm text-gray-600 dark:text-gray-400 mb-4">
            {error?.message ?? 'La planificación no existe o no tienes acceso a ella.'}
          </p>
          <button
            type="button"
            onClick={() => navigate('/planificaciones')}
            className="px-4 py-2 text-sm font-medium text-white bg-primary-600 hover:bg-primary-700 rounded-lg transition-colors"
          >
            Volver a mis planificaciones
          </button>
        </div>
      </div>
    );
  }

  const info = estadoInfo(plan.estado);

  const handleEstadoChange = (nuevoEstado: EstadoPlanificacion) => {
    actualizarPlanificacion.mutate({ id: plan.id, data: { estado: nuevoEstado } });
  };

  const handleValidar = () => {
    setReporteAbierto(true);
    validar.mutate(plan.id);
  };

  return (
    <div>
      <Breadcrumbs items={breadcrumbItems} />

      {/* Encabezado: título, estado editable y acciones */}
      <div className="bg-white dark:bg-gray-900 rounded-lg shadow-sm border border-gray-200 dark:border-gray-800 p-6 mb-6">
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
          <div>
            <div className="flex items-center space-x-3 mb-2">
              <h1 className="text-2xl font-bold text-gray-900 dark:text-gray-100">{plan.titulo}</h1>
              <span
                className={`px-2.5 py-1 text-xs font-medium rounded-full ${info.badgeClass}`}
                data-testid="estado-badge"
              >
                {info.label}
              </span>
            </div>
            <p className="text-sm text-gray-500 dark:text-gray-400">
              {plan.area_conocimiento} · Grado {plan.grado} · {plan.duracion_minutos} minutos ·
              Modificado el {formatFecha(plan.fecha_modificacion)}
            </p>
          </div>
          <div className="flex items-center space-x-3">
            <label htmlFor="estado-select" className="sr-only">
              Estado de la planificación
            </label>
            <select
              id="estado-select"
              value={plan.estado}
              onChange={(event) =>
                handleEstadoChange(event.target.value as EstadoPlanificacion)
              }
              disabled={actualizarPlanificacion.isPending}
              className="px-3 py-2 text-sm font-medium border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500 disabled:opacity-50 dark:bg-gray-800 dark:text-gray-100"
            >
              {ESTADOS_PLANIFICACION.map((estado) => (
                <option key={estado.value} value={estado.value}>
                  {estado.label}
                </option>
              ))}
            </select>
            <button
              type="button"
              onClick={handleValidar}
              disabled={validar.isPending}
              className="px-4 py-2 text-sm font-medium text-white bg-primary-600 hover:bg-primary-700 rounded-lg transition-colors disabled:opacity-50"
            >
              {validar.isPending ? 'Validando…' : '🔍 Validar'}
            </button>
          </div>
        </div>

        {actualizarPlanificacion.error && (
          <p className="mt-3 text-sm text-red-700 dark:text-red-400" role="alert">
            {actualizarPlanificacion.error.message}
          </p>
        )}
      </div>

      {/* Reporte de cumplimiento (POST /validation/validate) */}
      {reporteAbierto && (
        <div className="bg-white dark:bg-gray-900 rounded-lg shadow-sm border border-gray-200 dark:border-gray-800 p-6 mb-6">
          <h2 className="text-lg font-semibold text-gray-900 dark:text-gray-100 mb-4">
            Reporte de cumplimiento inclusivo
          </h2>
          {validar.isPending ? (
            <p className="text-gray-600 dark:text-gray-400">Ejecutando validación…</p>
          ) : validar.error ? (
            <div className="border border-red-200 dark:border-red-800 bg-red-50 dark:bg-red-900/30 rounded-lg p-4" role="alert">
              <p className="text-sm text-red-700 dark:text-red-400">{validar.error.message}</p>
            </div>
          ) : validar.data?.report ? (
            <ReporteCumplimiento report={validar.data.report} />
          ) : (
            <p className="text-sm text-gray-600 dark:text-gray-400">
              {validar.data?.error_message ??
                'La validación no devolvió un reporte. Revisa los datos de la planificación.'}
            </p>
          )}
        </div>
      )}

      {/* Secciones de solo lectura */}
      <SeccionesPlan plan={plan} />
    </div>
  );
};

export default PlanificacionDetallePage;