import React from 'react';
import {
  ComplianceLevel,
  ComplianceReport,
  ValidationIssue,
  ValidationSeverity,
} from '../types';

// =============================================================================
// Reporte de cumplimiento (DUA, Decreto 1421, estándares educativos).
// Componente compartido: paso 7 del wizard (validate-payload) y página de
// detalle (validate). Muestra nivel general, puntaje, issues agrupados por
// severidad y acciones requeridas/sugeridas.
// =============================================================================

const NIVEL_LABELS: Record<ComplianceLevel, string> = {
  compliant: 'Cumple',
  partially_compliant: 'Cumplimiento parcial',
  non_compliant: 'No cumple',
};

const NIVEL_CLASSES: Record<ComplianceLevel, string> = {
  compliant: 'bg-green-100 dark:bg-green-900/40 text-green-800 dark:text-green-300',
  partially_compliant: 'bg-yellow-100 dark:bg-yellow-900/40 text-yellow-800 dark:text-yellow-300',
  non_compliant: 'bg-red-100 dark:bg-red-900/40 text-red-800 dark:text-red-300',
};

const SEVERIDAD_ORDEN: ValidationSeverity[] = ['error', 'warning', 'info'];

const SEVERIDAD_LABELS: Record<ValidationSeverity, string> = {
  error: 'Error',
  warning: 'Advertencia',
  info: 'Información',
};

const SEVERIDAD_CLASSES: Record<ValidationSeverity, string> = {
  error: 'bg-red-100 dark:bg-red-900/40 text-red-800 dark:text-red-300',
  warning: 'bg-yellow-100 dark:bg-yellow-900/40 text-yellow-800 dark:text-yellow-300',
  info: 'bg-blue-100 dark:bg-blue-900/40 text-blue-800 dark:text-blue-300',
};

interface SeccionValidacionProps {
  titulo: string;
  nivel: ComplianceLevel;
  detalles: string[];
  issues: ValidationIssue[];
  recomendaciones: string[];
}

const SeccionValidacion: React.FC<SeccionValidacionProps> = ({
  titulo,
  nivel,
  detalles,
  issues,
  recomendaciones,
}) => (
  <div className="border border-gray-200 dark:border-gray-800 rounded-lg p-4">
    <div className="flex items-center justify-between mb-3">
      <h4 className="font-semibold text-gray-900 dark:text-gray-100">{titulo}</h4>
      <span
        className={`px-2 py-1 text-xs font-medium rounded-full ${NIVEL_CLASSES[nivel]}`}
      >
        {NIVEL_LABELS[nivel]}
      </span>
    </div>
    {detalles.length > 0 && (
      <ul className="text-sm text-gray-600 dark:text-gray-400 space-y-1 mb-3">
        {detalles.map((detalle) => (
          <li key={detalle}>• {detalle}</li>
        ))}
      </ul>
    )}
    {issues.length > 0 && (
      <ul className="text-sm space-y-2 mb-3" aria-label={`Issues de ${titulo}`}>
        {issues.map((issue) => (
          <li key={`${issue.code}-${issue.message}`} className="flex items-start space-x-2">
            <span
              className={`px-2 py-0.5 text-xs font-medium rounded-full shrink-0 ${SEVERIDAD_CLASSES[issue.severity]}`}
            >
              {SEVERIDAD_LABELS[issue.severity]}
            </span>
            <div>
              <p className="text-gray-800 dark:text-gray-200">{issue.message}</p>
              {issue.suggestion && (
                <p className="text-gray-500 dark:text-gray-400 text-xs mt-0.5">Sugerencia: {issue.suggestion}</p>
              )}
            </div>
          </li>
        ))}
      </ul>
    )}
    {recomendaciones.length > 0 && (
      <div className="text-sm">
        <p className="font-medium text-gray-700 dark:text-gray-300 mb-1">Recomendaciones:</p>
        <ul className="text-gray-600 dark:text-gray-400 space-y-1">
          {recomendaciones.map((rec) => (
            <li key={rec}>• {rec}</li>
          ))}
        </ul>
      </div>
    )}
  </div>
);

const ReporteCumplimiento: React.FC<{ report: ComplianceReport }> = ({ report }) => {
  const issuesPorSeveridad = (issues: ValidationIssue[]) =>
    SEVERIDAD_ORDEN.flatMap((severidad) =>
      issues.filter((issue) => issue.severity === severidad)
    );

  const { udl_validation: udl, decree_1421_validation: decreto, educational_standards_validation: estandares } = report;

  return (
    <div className="space-y-4" data-testid="reporte-cumplimiento">
      {/* Nivel general y puntaje */}
      <div className="flex items-center justify-between bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-800 rounded-lg p-4">
        <div>
          <p className="text-sm text-gray-600 dark:text-gray-400">Cumplimiento general</p>
          <span
            className={`inline-block mt-1 px-3 py-1 text-sm font-medium rounded-full ${NIVEL_CLASSES[report.overall_compliance]}`}
          >
            {NIVEL_LABELS[report.overall_compliance]}
          </span>
        </div>
        <div className="text-right">
          <p className="text-sm text-gray-600 dark:text-gray-400">Puntaje</p>
          <p className="text-2xl font-bold text-gray-900 dark:text-gray-100">
            {Math.round(report.compliance_score)}
            <span className="text-base font-normal text-gray-500 dark:text-gray-400"> / 100</span>
          </p>
        </div>
      </div>

      {/* Resumen de issues */}
      <p className="text-sm text-gray-600 dark:text-gray-400">
        {report.total_issues} issue{report.total_issues === 1 ? '' : 's'} en total —{' '}
        {report.critical_issues} crítico{report.critical_issues === 1 ? '' : 's'},{' '}
        {report.warnings} advertencia{report.warnings === 1 ? '' : 's'}.
      </p>

      <SeccionValidacion
        titulo="Diseño Universal para el Aprendizaje (DUA)"
        nivel={udl.compliance_level}
        detalles={[
          `Cobertura de principios: ${Math.round(udl.coverage_percentage)}%`,
          `Principios cubiertos: ${udl.covered_principles.length} de 9`,
        ]}
        issues={issuesPorSeveridad(udl.issues)}
        recomendaciones={udl.recommendations}
      />

      <SeccionValidacion
        titulo="Decreto 1421 de 2017 (educación inclusiva)"
        nivel={decreto.compliance_level}
        detalles={[
          decreto.required_adaptations_present
            ? 'Adaptaciones requeridas presentes'
            : 'Faltan adaptaciones requeridas',
          decreto.student_profiles_adequate
            ? 'Perfiles de estudiantes adecuados'
            : 'Perfiles de estudiantes insuficientes',
          decreto.evaluation_adaptations_present
            ? 'Adaptaciones en la evaluación presentes'
            : 'Faltan adaptaciones en la evaluación',
          decreto.accessibility_measures
            ? 'Medidas de accesibilidad presentes'
            : 'Faltan medidas de accesibilidad',
        ]}
        issues={issuesPorSeveridad(decreto.issues)}
        recomendaciones={decreto.recommendations}
      />

      <SeccionValidacion
        titulo="Estándares educativos"
        nivel={estandares.compliance_level}
        detalles={[
          estandares.curriculum_alignment
            ? 'Alineación curricular correcta'
            : 'Revisar la alineación curricular',
          estandares.learning_objectives_adequate
            ? 'Objetivos de aprendizaje adecuados'
            : 'Objetivos de aprendizaje insuficientes',
          estandares.assessment_methods_appropriate
            ? 'Métodos de evaluación apropiados'
            : 'Revisar los métodos de evaluación',
          estandares.time_allocation_reasonable
            ? 'Distribución del tiempo razonable'
            : 'Revisar la distribución del tiempo',
        ]}
        issues={issuesPorSeveridad(estandares.issues)}
        recomendaciones={estandares.recommendations}
      />

      {/* Acciones */}
      {report.required_actions.length > 0 && (
        <div className="border border-red-200 dark:border-red-800 bg-red-50 dark:bg-red-900/30 rounded-lg p-4">
          <p className="font-medium text-red-800 dark:text-red-400 mb-2">Acciones requeridas:</p>
          <ul className="text-sm text-red-700 dark:text-red-400 space-y-1">
            {report.required_actions.map((accion) => (
              <li key={accion}>• {accion}</li>
            ))}
          </ul>
        </div>
      )}
      {report.suggested_improvements.length > 0 && (
        <div className="border border-gray-200 dark:border-gray-800 rounded-lg p-4">
          <p className="font-medium text-gray-700 dark:text-gray-300 mb-2">Mejoras sugeridas:</p>
          <ul className="text-sm text-gray-600 dark:text-gray-400 space-y-1">
            {report.suggested_improvements.map((mejora) => (
              <li key={mejora}>• {mejora}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
};

export default ReporteCumplimiento;