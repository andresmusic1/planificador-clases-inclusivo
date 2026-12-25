import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import Breadcrumbs from '../components/Breadcrumbs';
import { usePlanificacionStats, usePlanificaciones } from '../hooks/usePlanificaciones';
import { estadoInfo, formatFecha } from '../utils/planificacion';

// Dashboard conectado a la API real (C3):
// - GET /planificaciones/stats  -> total/borrador/en_revision/aprobada/archivada/finalizado
// - GET /planificaciones/?size=5 -> últimas 5 planificaciones (el backend
//   ordena por fecha_modificación descendente por defecto).

const Dashboard: React.FC = () => {
  const navigate = useNavigate();

  const { data: stats, isLoading: statsLoading, isError: statsError } = usePlanificacionStats();
  const {
    data: recientes,
    isLoading: recientesLoading,
    isError: recientesError,
  } = usePlanificaciones({ page: 1, size: 5 });

  const statCards = [
    {
      label: 'Total Planificaciones',
      value: stats?.total,
      iconClass: 'bg-primary-100 dark:bg-primary-900/40',
      iconTextClass: 'text-primary-600 dark:text-primary-400',
      iconPath:
        'M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z',
    },
    {
      label: 'Borradores',
      value: stats?.borrador,
      iconClass: 'bg-yellow-100 dark:bg-yellow-900/40',
      iconTextClass: 'text-yellow-600 dark:text-yellow-400',
      iconPath:
        'M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z',
    },
    {
      label: 'En Revisión',
      value: stats?.en_revision,
      iconClass: 'bg-blue-100 dark:bg-blue-900/40',
      iconTextClass: 'text-blue-600 dark:text-blue-400',
      iconPath:
        'M15 12a3 3 0 11-6 0 3 3 0 016 0z M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z',
    },
    {
      label: 'Aprobadas',
      value: stats?.aprobada,
      iconClass: 'bg-green-100 dark:bg-green-900/40',
      iconTextClass: 'text-green-600 dark:text-green-400',
      iconPath:
        'M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z',
    },
  ];

  return (
    <div>
      <Breadcrumbs />
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-gray-100 mb-2">Dashboard</h1>
        <p className="text-gray-600 dark:text-gray-400">
          Bienvenido al Planificador de Clases Inclusivo. Aquí puedes gestionar tus
          planificaciones y acceder a todas las herramientas.
        </p>
      </div>

      {/* Estadísticas reales (GET /planificaciones/stats) */}
      {statsError && (
        <div className="bg-white dark:bg-gray-900 p-4 rounded-lg shadow-sm border border-red-200 dark:border-red-800 mb-6" role="alert">
          <p className="text-sm text-red-700 dark:text-red-400">No se pudieron cargar las estadísticas.</p>
        </div>
      )}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {statCards.map((card) => (
          <div
            key={card.label}
            className="bg-white dark:bg-gray-900 p-6 rounded-lg shadow-sm border border-gray-200 dark:border-gray-800"
          >
            <div className="flex items-center">
              <div className={`p-2 rounded-lg ${card.iconClass}`}>
                <svg
                  className={`w-6 h-6 ${card.iconTextClass}`}
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d={card.iconPath}
                  />
                </svg>
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600 dark:text-gray-400">{card.label}</p>
                <p className="text-2xl font-semibold text-gray-900 dark:text-gray-100">
                  {statsLoading ? '…' : card.value ?? 0}
                </p>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Acciones rápidas + planificaciones recientes */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div className="bg-white dark:bg-gray-900 p-6 rounded-lg shadow-sm border border-gray-200 dark:border-gray-800">
          <h2 className="text-lg font-semibold text-gray-900 dark:text-gray-100 mb-4">Acciones Rápidas</h2>
          <div className="space-y-3">
            <button
              type="button"
              onClick={() => navigate('/planificacion/nueva')}
              className="w-full flex items-center justify-between p-4 text-left bg-primary-50 dark:bg-primary-900/30 hover:bg-primary-100 dark:hover:bg-primary-900/50 rounded-lg transition-colors"
            >
              <div className="flex items-center space-x-3">
                <div className="p-2 bg-primary-600 rounded-lg">
                  <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                  </svg>
                </div>
                <span className="font-medium text-gray-900 dark:text-gray-100">Nueva Planificación</span>
              </div>
              <svg className="w-5 h-5 text-gray-400 dark:text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
              </svg>
            </button>

            <button
              type="button"
              onClick={() => navigate('/plantillas')}
              className="w-full flex items-center justify-between p-4 text-left bg-gray-50 dark:bg-gray-800 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-lg transition-colors"
            >
              <div className="flex items-center space-x-3">
                <div className="p-2 bg-gray-600 rounded-lg">
                  <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
                  </svg>
                </div>
                <span className="font-medium text-gray-900 dark:text-gray-100">Explorar Plantillas</span>
              </div>
              <svg className="w-5 h-5 text-gray-400 dark:text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
              </svg>
            </button>
          </div>
        </div>

        <div className="bg-white dark:bg-gray-900 p-6 rounded-lg shadow-sm border border-gray-200 dark:border-gray-800">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-gray-900 dark:text-gray-100">Planificaciones Recientes</h2>
            <button
              type="button"
              onClick={() => navigate('/planificaciones')}
              className="text-sm font-medium text-primary-600 dark:text-primary-400 hover:text-primary-700 dark:hover:text-primary-300 transition-colors"
            >
              Ver todas
            </button>
          </div>

          {recientesError ? (
            <p className="text-sm text-red-700 dark:text-red-400">No se pudieron cargar las planificaciones recientes.</p>
          ) : recientesLoading ? (
            <p className="text-gray-600 dark:text-gray-400">Cargando planificaciones recientes…</p>
          ) : recientes && recientes.items.length > 0 ? (
            <div className="space-y-3">
              {recientes.items.map((planificacion) => {
                const info = estadoInfo(planificacion.estado);
                return (
                  <div
                    key={planificacion.id}
                    className="flex items-center justify-between p-3 bg-gray-50 dark:bg-gray-800 rounded-lg"
                  >
                    <div>
                      {/* Enlace a la página de detalle (/planificacion/:id) */}
                      <p className="font-medium text-gray-900 dark:text-gray-100">
                        <Link
                          to={`/planificacion/${planificacion.id}`}
                          className="hover:text-primary-700 dark:hover:text-primary-300 transition-colors"
                        >
                          {planificacion.titulo}
                        </Link>
                      </p>
                      <p className="text-sm text-gray-500 dark:text-gray-400">
                        Grado {planificacion.grado} — Modificado el{' '}
                        {formatFecha(planificacion.fecha_modificacion)}
                      </p>
                    </div>
                    <span
                      className={`px-2 py-1 text-xs font-medium rounded-full ${info.badgeClass}`}
                    >
                      {info.label}
                    </span>
                  </div>
                );
              })}
            </div>
          ) : (
            <p className="text-gray-600 dark:text-gray-400">
              Aún no hay planificaciones. Crea la primera desde “Nueva Planificación”.
            </p>
          )}
        </div>
      </div>
    </div>
  );
};

export default Dashboard;