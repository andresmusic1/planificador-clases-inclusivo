import React from 'react';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import Dashboard from '../Dashboard';
import { PaginatedResponse, PlanificacionResumen, PlanificacionStats } from '../../types';

// Tests del Dashboard conectado a la API real (C3): el fetch global se
// mockea para simular GET /planificaciones/stats y GET /planificaciones/.

const mockStats = (overrides: Partial<PlanificacionStats> = {}): PlanificacionStats => ({
  total: 12,
  borrador: 4,
  en_revision: 3,
  aprobada: 5,
  archivada: 0,
  finalizado: 0,
  ...overrides,
});

const mockPlanificacion = (
  overrides: Partial<PlanificacionResumen> = {}
): PlanificacionResumen => ({
  id: 'p1',
  titulo: 'Fracciones básicas',
  area_conocimiento: 'Matemáticas',
  grado: '5°',
  duracion_minutos: 90,
  objetivo_general: 'Introducir las fracciones con enfoque DUA.',
  objetivos_especificos: [],
  docente_id: 'd1',
  estado: 'borrador',
  fecha_creacion: '2026-01-01T00:00:00',
  fecha_modificacion: '2026-01-15T00:00:00',
  ...overrides,
});

function mockResponse(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: () => Promise.resolve(body),
    text: () => Promise.resolve(JSON.stringify(body)),
  } as unknown as Response;
}

function renderDashboard() {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: { retry: false },
      mutations: { retry: false },
    },
  });

  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter>
        <Dashboard />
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

describe('Dashboard', () => {
  it('renders the heading and welcome text', async () => {
    fetchMock.mockImplementation((input: unknown) => {
      const url = String(input);
      if (url.includes('/planificaciones/stats')) {
        return Promise.resolve(mockResponse(mockStats()));
      }
      return Promise.resolve(mockResponse(mockPageOf([])));
    });

    renderDashboard();

    expect(screen.getByRole('heading', { name: 'Dashboard' })).toBeInTheDocument();
    expect(
      screen.getByText(/Bienvenido al Planificador de Clases Inclusivo/)
    ).toBeInTheDocument();
  });

  it('renders the real stats from GET /planificaciones/stats', async () => {
    fetchMock.mockImplementation((input: unknown) => {
      const url = String(input);
      if (url.includes('/planificaciones/stats')) {
        return Promise.resolve(mockResponse(mockStats()));
      }
      return Promise.resolve(mockResponse(mockPageOf([])));
    });

    renderDashboard();

    expect(await screen.findByText('12')).toBeInTheDocument();
    expect(screen.getByText('4')).toBeInTheDocument();
    expect(screen.getByText('3')).toBeInTheDocument();
    expect(screen.getByText('5')).toBeInTheDocument();
    expect(screen.getByText('Total Planificaciones')).toBeInTheDocument();
    expect(screen.getByText('Aprobadas')).toBeInTheDocument();
  });

  it('renders recent lesson plans with their real estado', async () => {
    fetchMock.mockImplementation((input: unknown) => {
      const url = String(input);
      if (url.includes('/planificaciones/stats')) {
        return Promise.resolve(mockResponse(mockStats()));
      }
      return Promise.resolve(
        mockResponse(
          mockPageOf([
            mockPlanificacion(),
            mockPlanificacion({
              id: 'p2',
              titulo: 'El sistema solar',
              area_conocimiento: 'Ciencias',
              grado: '4°',
              estado: 'aprobada',
            }),
          ])
        )
      );
    });

    renderDashboard();

    expect(await screen.findByText('Fracciones básicas')).toBeInTheDocument();
    expect(screen.getByText('El sistema solar')).toBeInTheDocument();
    // Estados reales del backend (borrador/en_revision/aprobada/archivada)
    expect(screen.getByText('Borrador')).toBeInTheDocument();
    expect(screen.getByText('Aprobada')).toBeInTheDocument();
  });

  it('shows an empty message when there are no recent lesson plans', async () => {
    fetchMock.mockImplementation((input: unknown) => {
      const url = String(input);
      if (url.includes('/planificaciones/stats')) {
        return Promise.resolve(mockResponse(mockStats()));
      }
      return Promise.resolve(mockResponse(mockPageOf([])));
    });

    renderDashboard();

    expect(
      await screen.findByText(/Aún no hay planificaciones\. Crea la primera/)
    ).toBeInTheDocument();
  });

  it('shows error alerts when the API fails', async () => {
    fetchMock.mockResolvedValue(mockResponse({ detail: 'Error HTTP 500' }, 500));

    renderDashboard();

    expect(
      await screen.findByText('No se pudieron cargar las estadísticas.')
    ).toBeInTheDocument();
    expect(
      screen.getByText('No se pudieron cargar las planificaciones recientes.')
    ).toBeInTheDocument();
  });
});

function mockPageOf(items: PlanificacionResumen[]): PaginatedResponse<PlanificacionResumen> {
  return {
    items,
    total: items.length,
    page: 1,
    size: 5,
    pages: 1,
  };
}