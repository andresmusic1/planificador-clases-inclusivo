import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import PlanificacionDetallePage from '../PlanificacionDetallePage';
import { ComplianceReport, Planificacion } from '../../types';

// Tests de la página de detalle (/planificacion/:id): carga vía
// GET /planificaciones/{id}, cambio de estado (PUT), validación de
// cumplimiento (POST /validation/validate) y secciones de solo lectura.

const mockPlan = (overrides: Partial<Planificacion> = {}): Planificacion => ({
  id: 'p1',
  titulo: 'Fracciones básicas',
  area_conocimiento: 'Matemáticas',
  grado: '5°',
  duracion_minutos: 90,
  objetivo_general: 'Introducir las fracciones con enfoque DUA.',
  objetivos_especificos: ['Identificar la unidad fraccionaria en una figura'],
  perfiles_estudiantes: [],
  momento_inicio: null,
  momento_desarrollo: null,
  momento_cierre: null,
  recursos: [],
  evaluacion: null,
  adaptaciones_dua: [],
  cumplimiento_normativo: null,
  docente_id: 'd1',
  estado: 'borrador',
  fecha_creacion: '2026-01-01T00:00:00',
  fecha_modificacion: '2026-01-15T00:00:00',
  ...overrides,
});

const mockReport: ComplianceReport = {
  planificacion_id: 'p1',
  validation_timestamp: '2026-01-15T00:00:00',
  overall_compliance: 'partially_compliant',
  compliance_score: 72,
  udl_validation: {
    compliance_level: 'partially_compliant',
    coverage_percentage: 66.7,
    covered_principles: ['opciones_percepcion'],
    missing_principles: ['opciones_expresion'],
    principle_distribution: {},
    issues: [],
    recommendations: [],
  },
  decree_1421_validation: {
    compliance_level: 'compliant',
    required_adaptations_present: true,
    student_profiles_adequate: true,
    evaluation_adaptations_present: true,
    accessibility_measures: true,
    issues: [],
    recommendations: [],
  },
  educational_standards_validation: {
    compliance_level: 'compliant',
    curriculum_alignment: true,
    learning_objectives_adequate: true,
    assessment_methods_appropriate: true,
    time_allocation_reasonable: true,
    issues: [],
    recommendations: [],
  },
  total_issues: 0,
  critical_issues: 0,
  warnings: 0,
  required_actions: [],
  suggested_improvements: [],
  visual_indicators: {},
};

function mockResponse(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: () => Promise.resolve(body),
    text: () => Promise.resolve(JSON.stringify(body)),
  } as unknown as Response;
}

function renderPage(initialEntry = '/planificacion/p1') {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: { retry: false },
      mutations: { retry: false },
    },
  });

  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[initialEntry]}>
        <Routes>
          <Route path="/planificacion/:id" element={<PlanificacionDetallePage />} />
          <Route path="/planificaciones" element={<div>Mis planificaciones</div>} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>
  );
}

let fetchMock: jest.SpyInstance;

beforeEach(() => {
  fetchMock = jest.spyOn(globalThis, 'fetch');
});

afterEach(() => {
  fetchMock.mockRestore();
});

describe('PlanificacionDetallePage', () => {
  it('muestra el estado de carga mientras llega la planificación', () => {
    // Promesa que nunca resuelve: la query queda en estado loading.
    fetchMock.mockImplementation(() => new Promise<Response>(() => {}));

    renderPage();

    expect(screen.getByText('Cargando planificación…')).toBeInTheDocument();
  });

  it('renderiza la planificación con su estado y las secciones de solo lectura', async () => {
    fetchMock.mockResolvedValue(mockResponse(mockPlan()));

    renderPage();

    expect(
      await screen.findByRole('heading', { level: 1, name: 'Fracciones básicas' })
    ).toBeInTheDocument();
    expect(screen.getByTestId('estado-badge')).toHaveTextContent('Borrador');
    expect(screen.getByLabelText('Estado de la planificación')).toHaveValue('borrador');
    expect(screen.getByTestId('secciones-plan')).toBeInTheDocument();
    expect(screen.getByText('Información básica')).toBeInTheDocument();
    expect(screen.getByText('Identificar la unidad fraccionaria en una figura')).toBeInTheDocument();
  });

  it('muestra el estado de error cuando la planificación no existe', async () => {
    fetchMock.mockResolvedValue(mockResponse({ detail: 'Not found' }, 404));

    renderPage();

    expect(await screen.findByText('No se pudo cargar la planificación.')).toBeInTheDocument();
    expect(
      screen.getByRole('button', { name: 'Volver a mis planificaciones' })
    ).toBeInTheDocument();
  });

  it('cambia el estado vía PUT /planificaciones/{id}', async () => {
    fetchMock.mockImplementation((input: unknown, init?: RequestInit) => {
      const method = init?.method ?? 'GET';
      if (method === 'GET') {
        return Promise.resolve(mockResponse(mockPlan()));
      }
      if (method === 'PUT') {
        return Promise.resolve(mockResponse(mockPlan({ estado: 'aprobada' })));
      }
      return Promise.resolve(mockResponse({ detail: 'Not found' }, 404));
    });

    renderPage();
    await screen.findByRole('heading', { level: 1, name: 'Fracciones básicas' });

    fireEvent.change(screen.getByLabelText('Estado de la planificación'), {
      target: { value: 'aprobada' },
    });

    await waitFor(() => {
      const put = fetchMock.mock.calls.find(
        (call) => ((call[1] as RequestInit)?.method ?? 'GET') === 'PUT'
      );
      expect(put).toBeDefined();
      expect(String(put?.[0])).toContain('/planificaciones/p1');
      expect(JSON.parse((put?.[1] as RequestInit)?.body as string)).toEqual({
        estado: 'aprobada',
      });
    });
  });

  it('ejecuta la validación y muestra el reporte de cumplimiento', async () => {
    fetchMock.mockImplementation((input: unknown, init?: RequestInit) => {
      const method = init?.method ?? 'GET';
      if (method === 'GET') {
        return Promise.resolve(mockResponse(mockPlan()));
      }
      if (method === 'POST' && String(input).includes('/validation/validate')) {
        return Promise.resolve(
          mockResponse({
            success: true,
            report: mockReport,
            processing_time_ms: 12,
          })
        );
      }
      return Promise.resolve(mockResponse({ detail: 'Not found' }, 404));
    });

    renderPage();
    await screen.findByRole('heading', { level: 1, name: 'Fracciones básicas' });

    fireEvent.click(screen.getByRole('button', { name: /Validar/ }));

    expect(await screen.findByTestId('reporte-cumplimiento')).toBeInTheDocument();
    expect(screen.getByText('Cumplimiento general')).toBeInTheDocument();
    // 'Cumplimiento parcial' aparece en el nivel general y en la sección DUA.
    expect(screen.getAllByText('Cumplimiento parcial').length).toBeGreaterThanOrEqual(1);

    // El POST va contra /validation/validate con el id de la planificación.
    await waitFor(() => {
      const post = fetchMock.mock.calls.find(
        (call) => ((call[1] as RequestInit)?.method ?? 'GET') === 'POST'
      );
      expect(post).toBeDefined();
      expect(String(post?.[0])).toContain('/validation/validate');
      expect(JSON.parse((post?.[1] as RequestInit)?.body as string)).toEqual({
        planificacion_id: 'p1',
      });
    });
  });

  it('muestra el mensaje de error cuando la validación falla', async () => {
    fetchMock.mockImplementation((input: unknown, init?: RequestInit) => {
      const method = init?.method ?? 'GET';
      if (method === 'GET') {
        return Promise.resolve(mockResponse(mockPlan()));
      }
      if (method === 'POST') {
        return Promise.resolve(mockResponse({ detail: 'Error de validación' }, 500));
      }
      return Promise.resolve(mockResponse({ detail: 'Not found' }, 404));
    });

    renderPage();
    await screen.findByRole('heading', { level: 1, name: 'Fracciones básicas' });

    fireEvent.click(screen.getByRole('button', { name: /Validar/ }));

    expect(await screen.findByText('Error de validación')).toBeInTheDocument();
  });
});
