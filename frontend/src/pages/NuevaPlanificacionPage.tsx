import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import Breadcrumbs from '../components/Breadcrumbs';
import Stepper from '../components/wizard/Stepper';
import PasoBasico from '../components/wizard/PasoBasico';
import PasoPerfiles from '../components/wizard/PasoPerfiles';
import PasoMomento from '../components/wizard/PasoMomento';
import PasoRecursosEvaluacion from '../components/wizard/PasoRecursosEvaluacion';
import PasoValidacion from '../components/wizard/PasoValidacion';
import { useCreatePlanificacion, useUpdatePlanificacion } from '../hooks/usePlanificaciones';
import { DatosWizard, MomentoClase, TipoMomento } from '../types';
import { formatFecha } from '../utils/planificacion';
import { aPayload, claveMomento, datosIniciales, mensajePasoIncompleto } from '../utils/wizardValidation';
import { clearDraft, loadDraft, saveDraft, WizardDraft } from '../utils/wizardDraft';

// =============================================================================
// NuevaPlanificacionPage: wizard de 7 pasos para planificar una clase
// inclusiva (DUA, Decreto 1421, secuencia didáctica MEN). El progreso se
// autoguarda en localStorage (borrador) con opciones de restaurar o
// descartar; la navegación libre permite volver a cualquier paso alcanzado.
// =============================================================================

const NuevaPlanificacionPage: React.FC = () => {
  const navigate = useNavigate();

  const [datos, setDatos] = useState<DatosWizard>(datosIniciales);
  const [pasoActual, setPasoActual] = useState(0);
  const [maxPasoAlcanzado, setMaxPasoAlcanzado] = useState(0);
  const [pasosCompletados, setPasosCompletados] = useState<number[]>([]);
  const [tocado, setTocado] = useState(false);
  const [pasoError, setPasoError] = useState<string | null>(null);
  const [draftPendiente, setDraftPendiente] = useState<WizardDraft | null>(null);

  const crearPlanificacion = useCreatePlanificacion();
  const actualizarPlanificacion = useUpdatePlanificacion();

  // ¿Hay un borrador autoguardado de una sesión anterior?
  useEffect(() => {
    setDraftPendiente(loadDraft());
  }, []);

  // Autoguardado: solo después de la primera edición del docente.
  useEffect(() => {
    if (!tocado) return;
    saveDraft({ datos, pasoActual, maxPasoAlcanzado, pasosCompletados });
  }, [tocado, datos, pasoActual, maxPasoAlcanzado, pasosCompletados]);

  const cambiarDatos = (parcial: Partial<DatosWizard>) => {
    setDatos((previos) => ({ ...previos, ...parcial }));
    setTocado(true);
    setPasoError(null);
  };

  const cambiarMomento = (tipo: TipoMomento, momento: MomentoClase | null) => {
    cambiarDatos({ [claveMomento(tipo)]: momento } as Partial<DatosWizard>);
  };

  const irASiguiente = () => {
    const mensaje = mensajePasoIncompleto(pasoActual, datos);
    if (mensaje) {
      setPasoError(mensaje);
      return;
    }
    setPasosCompletados((previos) =>
      previos.includes(pasoActual) ? previos : [...previos, pasoActual]
    );
    setMaxPasoAlcanzado((previo) => Math.max(previo, pasoActual + 1));
    setPasoActual((previo) => previo + 1);
    setTocado(true);
    setPasoError(null);
  };

  const irAAnterior = () => {
    setPasoActual((previo) => Math.max(0, previo - 1));
    setPasoError(null);
  };

  const irAPaso = (paso: number) => {
    if (paso <= maxPasoAlcanzado) {
      setPasoActual(paso);
      setPasoError(null);
    }
  };

  const restaurarBorrador = (draft: WizardDraft) => {
    setDatos(draft.datos);
    setPasoActual(draft.pasoActual);
    setMaxPasoAlcanzado(draft.maxPasoAlcanzado);
    setPasosCompletados(draft.pasosCompletados);
    setTocado(true);
    setDraftPendiente(null);
  };

  const descartarBorrador = () => {
    clearDraft();
    setDraftPendiente(null);
  };

  const errorAccion =
    crearPlanificacion.error?.message ?? actualizarPlanificacion.error?.message ?? null;

  const guardarBorrador = () => {
    crearPlanificacion.mutate(aPayload(datos), {
      onSuccess: (resumen) => {
        clearDraft();
        navigate(`/planificacion/${resumen.id}`);
      },
    });
  };

  const finalizarPlanificacion = () => {
    crearPlanificacion.mutate(aPayload(datos), {
      onSuccess: async (resumen) => {
        try {
          await actualizarPlanificacion.mutateAsync({
            id: resumen.id,
            data: { estado: 'finalizado' },
          });
          clearDraft();
          navigate(`/planificacion/${resumen.id}`);
        } catch {
          // El error queda expuesto en actualizarPlanificacion.error.
        }
      },
    });
  };

  const renderPaso = () => {
    switch (pasoActual) {
      case 0:
        return <PasoBasico datos={datos} onChange={cambiarDatos} />;
      case 1:
        return <PasoPerfiles datos={datos} onChange={cambiarDatos} />;
      case 2:
        return (
          <PasoMomento
            tipo="inicio"
            datos={datos}
            onCambiarMomento={(momento) => cambiarMomento('inicio', momento)}
          />
        );
      case 3:
        return (
          <PasoMomento
            tipo="desarrollo"
            datos={datos}
            onCambiarMomento={(momento) => cambiarMomento('desarrollo', momento)}
          />
        );
      case 4:
        return (
          <PasoMomento
            tipo="cierre"
            datos={datos}
            onCambiarMomento={(momento) => cambiarMomento('cierre', momento)}
          />
        );
      case 5:
        return <PasoRecursosEvaluacion datos={datos} onChange={cambiarDatos} />;
      default:
        return (
          <PasoValidacion
            datos={datos}
            onGuardarBorrador={guardarBorrador}
            onFinalizar={finalizarPlanificacion}
            guardando={crearPlanificacion.isPending}
            finalizando={crearPlanificacion.isPending || actualizarPlanificacion.isPending}
            errorAccion={errorAccion}
          />
        );
    }
  };

  const esUltimoPaso = pasoActual === 6;

  return (
    <div>
      <Breadcrumbs />
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900 dark:text-gray-100 mb-2">Nueva Planificación</h1>
          <p className="text-gray-600 dark:text-gray-400">
            Planeación inclusiva en 7 pasos: DUA, Decreto 1421 y secuencia didáctica MEN.
          </p>
        </div>
        {tocado && (
          <span className="text-xs text-gray-500 dark:text-gray-400 bg-gray-100 dark:bg-gray-700 px-3 py-1.5 rounded-full">
            Borrador autoguardado ✓
          </span>
        )}
      </div>

      {/* Banner de borrador autoguardado */}
      {draftPendiente && (
        <div
          className="bg-amber-50 dark:bg-amber-900/30 border border-amber-200 dark:border-amber-800 rounded-lg p-4 mb-6"
          data-testid="banner-borrador"
          role="status"
        >
          <p className="text-sm text-amber-900 dark:text-amber-200 font-medium mb-1">
            Tienes un borrador autoguardado ({formatFecha(draftPendiente.guardadoEn)}).
          </p>
          <p className="text-sm text-amber-800 dark:text-amber-300 mb-3">
            Puedes restaurarlo para continuar donde lo dejaste o descartarlo para empezar de
            cero.
          </p>
          <div className="flex space-x-3">
            <button
              type="button"
              onClick={() => restaurarBorrador(draftPendiente)}
              className="px-4 py-2 text-sm font-medium text-white bg-primary-600 hover:bg-primary-700 rounded-lg transition-colors"
            >
              Restaurar borrador
            </button>
            <button
              type="button"
              onClick={descartarBorrador}
              className="px-4 py-2 text-sm font-medium text-gray-700 dark:text-gray-200 bg-white dark:bg-gray-800 border border-gray-300 dark:border-gray-600 hover:bg-gray-50 dark:hover:bg-gray-700 rounded-lg transition-colors"
            >
              Descartar borrador
            </button>
          </div>
        </div>
      )}

      <Stepper
        pasoActual={pasoActual}
        maxPasoAlcanzado={maxPasoAlcanzado}
        pasosCompletados={pasosCompletados}
        onIrAPaso={irAPaso}
      />

      <div className="bg-white dark:bg-gray-900 rounded-lg shadow-sm border border-gray-200 dark:border-gray-800 p-6 mb-6">
        {renderPaso()}
      </div>

      {pasoError && (
        <div className="bg-white dark:bg-gray-900 p-4 rounded-lg shadow-sm border border-red-200 dark:border-red-800 mb-6" role="alert">
          <p className="text-sm text-red-700 dark:text-red-400">{pasoError}</p>
        </div>
      )}

      {/* Navegación inferior */}
      <div className="flex items-center justify-between">
        <button
          type="button"
          onClick={irAAnterior}
          disabled={pasoActual === 0}
          className="px-4 py-2 text-sm font-medium text-gray-700 dark:text-gray-200 bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 dark:hover:bg-gray-700 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
        >
          ← Anterior
        </button>
        {!esUltimoPaso && (
          <button
            type="button"
            onClick={irASiguiente}
            className="px-4 py-2 text-sm font-medium text-white bg-primary-600 hover:bg-primary-700 rounded-lg transition-colors"
          >
            Siguiente →
          </button>
        )}
      </div>

      {/* Error de creación (además del mostrado en el paso 7) */}
      {pasoActual !== 6 && errorAccion && (
        <div className="bg-white dark:bg-gray-900 p-4 rounded-lg shadow-sm border border-red-200 dark:border-red-800 mt-6" role="alert">
          <p className="text-sm text-red-700 dark:text-red-400">{errorAccion}</p>
        </div>
      )}
    </div>
  );
};

export default NuevaPlanificacionPage;