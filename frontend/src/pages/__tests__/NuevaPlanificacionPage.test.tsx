import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import NuevaPlanificacionPage from '../NuevaPlanificacionPage';
import { Actividad, DatosWizard, MomentoClase, PlanificacionResumen } from '../../types';
import { actividadVacia } from '../../utils/wizardValidation';
import { WIZARD_DRAFT_KEY, WIZARD_DRAFT_VERSION, WizardDraft } from '../../utils/wizardDraft';

// Tests del wizard (7 pasos): gating por pasos, autoguardado en localStorage
// con banner de restaurar/descartar, y creación/finalización vía la API.
// No hay queries al montar la página, así que fetch solo se usa en las
// mutaciones de guardar/finalizar.

function mockResponse(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: () => Promise.resolve(body),
    text: () => Promise.resolve(JSON.stringify(body)),
  } as unknown as Response;
}

const mockResumen = (overrides: Partial<PlanificacionResumen> = {}): PlanificacionResumen => ({
  id: 'nueva-9',
  titulo: 'Fracciones con material concreto',
  area_conocimiento: 'Matemáticas',
  grado: '5°',
  duracion_minutos: 90,
  objetivo_general: 'Introducir las fracciones propias con material concreto y enfoque DUA.',
  objetivos_especificos: [],
  docente_id: 'd1',
  estado: 'borrador',
  fecha_creacion: '2026-01-01T00:00:00',
  fecha_modificacion: '2026-01-01T00:00:00',
  ...overrides,
});

// --- Helpers de datos completos (cumplen todos los requisitos de finalizar) ---

function actividadValida(overrides: Partial<Actividad> = {}): Actividad {
  return {
    ...actividadVacia(),
    nombre: 'Exploración con material concreto',
    descripcion: 'Los estudiantes manipulan fracciones concretas para explorar la unidad.',
    duracion_minutos: 15,
    ...overrides,
  };
}

function momentoValido(tipo: MomentoClase['tipo'], duracion: number): MomentoClase {
  return {
    tipo,
    duracion_minutos: duracion,
    actividades: [actividadValida({ duracion_minutos: duracion })],
    principios_dua: [],
    recursos_necesarios: [],
    objetivos_momento: [],
  };
}

function datosCompletos(): DatosWizard {
  return {
    titulo: 'Fracciones con material concreto',
    area_conocimiento: 'Matemáticas',
    grado: '5°',
    duracion_minutos: 90,
    objetivo_general: 'Introducir las fracciones propias con material concreto y enfoque DUA.',
    objetivos_especificos: ['Identificar la unidad fraccionaria en una figura concrete'],
    referentes_curriculares: [],
    perfiles_estudiantes: [
      {
        tipo: 'regular',
        categoria: 'regular',
        necesidades_especiales: [],
        adaptaciones_requeridas: [],
        fortalezas: [],
        desafios: [],
      },
    ],
    momento_inicio: momentoValido('inicio', 15),
    momento_desarrollo: momentoValido('desarrollo', 60),
    momento_cierre: momentoValido('cierre', 15),
    recursos: [],
    evaluacion: null,
    adaptaciones_dua: [],
  };
}

function seedDraft(overrides: Partial<WizardDraft> = {}): void {
  const draft: WizardDraft = {
    version: WIZARD_DRAFT_VERSION,
    datos: datosCompletos(),
    pasoActual: 6,
    maxPasoAlcanzado: 6,
    pasosCompletados: [0, 1, 2, 3, 4, 5],
    guardadoEn: new Date().toISOString(),
    ...overrides,
  };
  localStorage.setItem(WIZARD_DRAFT_KEY, JSON.stringify(draft));
}

function renderPage() {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: { retry: false },
      mutations: { retry: false },
    },
  });

  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter>
        <NuevaPlanificacionPage />
      </MemoryRouter>
    </QueryClientProvider>
  );
}

function completarPasoBasico(): void {
  fireEvent.change(screen.getByLabelText(/Título de la clase/), {
    target: { value: 'Fracciones básicas' },
  });
  fireEvent.change(screen.getByLabelText(/Área de conocimiento/), {
    target: { value: 'Matemáticas' },
  });
  fireEvent.change(screen.getByLabelText(/Grado \*/), { target: { value: '5°' } });
  fireEvent.change(screen.getByLabelText(/Objetivo general/), {
    target: { value: 'Introducir las fracciones con enfoque DUA en el aula.' },
  });
}

let fetchMock: jest.SpyInstance;

beforeEach(() => {
  localStorage.clear();
  fetchMock = jest.spyOn(globalThis, 'fetch');
});

afterEach(() => {
  fetchMock.mockRestore();
});

describe('NuevaPlanificacionPage', () => {
  it('renderiza el paso 1 y bloquea el avance cuando la información básica está incompleta', async () => {
    renderPage();

    expect(
      screen.getByRole('heading', { level: 1, name: 'Nueva Planificación' })
    ).toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: 'Siguiente →' }));

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Completa la información básica'
    );
    // Sigue en el paso 1: el formulario básico continúa visible.
    expect(screen.getByLabelText(/Título de la clase/)).toBeInTheDocument();
  });

  it('avanza al paso 2 (perfiles) cuando la información básica está completa', () => {
    renderPage();
    completarPasoBasico();

    fireEvent.click(screen.getByRole('button', { name: 'Siguiente →' }));

    expect(screen.getByText('Perfiles anónimos, por privacidad')).toBeInTheDocument();
    expect(
      screen.getByText(/Aún no hay perfiles\. Agrega al menos un perfil para continuar/)
    ).toBeInTheDocument();
  });

  it('el paso 2 exige al menos un perfil y con él se avanza a los momentos', () => {
    renderPage();
    completarPasoBasico();
    fireEvent.click(screen.getByRole('button', { name: 'Siguiente →' }));

    // Sin perfiles: el gating bloquea el avance.
    fireEvent.click(screen.getByRole('button', { name: 'Siguiente →' }));
    expect(screen.getByRole('alert')).toHaveTextContent(
      'Agrega al menos un perfil de estudiante'
    );

    // Se agrega un perfil anónimo (categoría regular) y se avanza.
    fireEvent.click(screen.getByRole('button', { name: '+ Estudiante regular' }));
    expect(screen.getByTestId('perfil-card-0')).toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: 'Siguiente →' }));
    expect(screen.getByTestId('paso-momento-inicio')).toBeInTheDocument();
  });

  it('autoguarda el borrador en localStorage después de la primera edición', async () => {
    renderPage();

    fireEvent.change(screen.getByLabelText(/Título de la clase/), {
      target: { value: 'Fracciones básicas' },
    });

    expect(await screen.findByText('Borrador autoguardado ✓')).toBeInTheDocument();

    const raw = localStorage.getItem(WIZARD_DRAFT_KEY);
    expect(raw).not.toBeNull();
    const draft = JSON.parse(raw as string) as WizardDraft;
    expect(draft.datos.titulo).toBe('Fracciones básicas');
    expect(draft.pasoActual).toBe(0);
  });

  it('muestra el banner de borrador guardado y permite descartarlo', async () => {
    seedDraft({ datos: datosInicialesComoSeed(), pasoActual: 0, maxPasoAlcanzado: 0 });

    renderPage();

    expect(await screen.findByTestId('banner-borrador')).toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: 'Descartar borrador' }));

    await waitFor(() =>
      expect(screen.queryByTestId('banner-borrador')).not.toBeInTheDocument()
    );
    expect(localStorage.getItem(WIZARD_DRAFT_KEY)).toBeNull();
  });

  it('restaura un borrador guardado y salta al paso en el que quedó', async () => {
    seedDraft();

    renderPage();

    fireEvent.click(await screen.findByRole('button', { name: 'Restaurar borrador' }));

    // El borrador restaurado estaba en el paso 7 (validación).
    expect(screen.getByTestId('paso-validacion')).toBeInTheDocument();
    expect(screen.queryByLabelText(/Título de la clase/)).not.toBeInTheDocument();
  });

  it('Guardar borrador crea la planificación vía POST y limpia el borrador local', async () => {
    fetchMock.mockImplementation((input: unknown, init?: RequestInit) => {
      const method = init?.method ?? 'GET';
      if (method === 'POST' && String(input).includes('/planificaciones/')) {
        return Promise.resolve(mockResponse(mockResumen(), 201));
      }
      return Promise.resolve(mockResponse({ detail: 'Not found' }, 404));
    });

    seedDraft();
    renderPage();
    fireEvent.click(await screen.findByRole('button', { name: 'Restaurar borrador' }));
    fireEvent.click(screen.getByRole('button', { name: 'Guardar borrador' }));

    await waitFor(() => {
      const post = fetchMock.mock.calls.find(
        (call) => ((call[1] as RequestInit)?.method ?? 'GET') === 'POST'
      );
      expect(post).toBeDefined();
      const body = JSON.parse((post?.[1] as RequestInit)?.body as string);
      expect(body.titulo).toBe('Fracciones con material concreto');
      expect(body.duracion_minutos).toBe(90);
      expect(body.momento_inicio.duracion_minutos).toBe(15);
      expect(body.objetivos_especificos).toHaveLength(1);
    });

    await waitFor(() => expect(localStorage.getItem(WIZARD_DRAFT_KEY)).toBeNull());
  });

  it('Finalizar planificación hace POST y luego PUT marcándola como finalizado', async () => {
    fetchMock.mockImplementation((input: unknown, init?: RequestInit) => {
      const method = init?.method ?? 'GET';
      if (method === 'POST' && String(input).includes('/planificaciones/')) {
        return Promise.resolve(mockResponse(mockResumen(), 201));
      }
      if (method === 'PUT' && String(input).includes('/planificaciones/')) {
        return Promise.resolve(mockResponse(mockResumen({ estado: 'finalizado' })));
      }
      return Promise.resolve(mockResponse({ detail: 'Not found' }, 404));
    });

    seedDraft();
    renderPage();
    fireEvent.click(await screen.findByRole('button', { name: 'Restaurar borrador' }));

    const botonFinalizar = screen.getByRole('button', { name: 'Finalizar planificación' });
    expect(botonFinalizar).toBeEnabled();
    fireEvent.click(botonFinalizar);

    await waitFor(() => {
      const llamadas = fetchMock.mock.calls.map((call) => ({
        url: String(call[0]),
        method: ((call[1] as RequestInit)?.method ?? 'GET') as string,
        body: (call[1] as RequestInit)?.body as string | undefined,
      }));
      const post = llamadas.find((l) => l.method === 'POST');
      const put = llamadas.find((l) => l.method === 'PUT');
      expect(post).toBeDefined();
      expect(put).toBeDefined();
      // El PUT va contra el id devuelto por el POST y marca estado finalizado.
      expect(put?.url).toContain('/planificaciones/nueva-9');
      expect(JSON.parse(put?.body as string)).toEqual({ estado: 'finalizado' });
    });

    await waitFor(() => expect(localStorage.getItem(WIZARD_DRAFT_KEY)).toBeNull());
  });
});

// Variante mínima del seed para el test de descarte (datos vacíos, paso 0).
function datosInicialesComoSeed(): DatosWizard {
  return {
    titulo: '',
    area_conocimiento: '',
    grado: '',
    duracion_minutos: 90,
    objetivo_general: '',
    objetivos_especificos: [],
    referentes_curriculares: [],
    perfiles_estudiantes: [],
    momento_inicio: null,
    momento_desarrollo: null,
    momento_cierre: null,
    recursos: [],
    evaluacion: null,
    adaptaciones_dua: [],
  };
}
