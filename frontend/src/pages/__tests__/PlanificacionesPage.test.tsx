import React from 'react';
import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import PlanificacionesPage from '../PlanificacionesPage';
import { PaginatedResponse, PlanificacionResumen } from '../../types';

// Tests de la página conectada a la API real (C2). El fetch global se
// mockea para simular el backend: GET /planificaciones/ paginado, PUT para
// cambios de estado y DELETE (204) para eliminaciones.

const TEST_TOKENS = {
  access_token: 'test-access-token',
  refresh_token: 'test-refresh-token',
  token_type: 'bearer',
};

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

const mockPage = (items: PlanificacionResumen[]): PaginatedResponse<PlanificacionResumen> => ({
  items,
  total: items.length,
  page: 1,
  size: 10,
  pages: 1,
});

function mockResponse(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: () => Promise.resolve(body),
    text: () => Promise.resolve(JSON.stringify(body)),
  } as unknown as Response;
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
        <PlanificacionesPage />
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

describe('PlanificacionesPage', () => {
  it('renders the lesson plans returned by the API', async () => {
    fetchMock.mockImplementation((input: unknown, init?: RequestInit) => {
      const method = init?.method ?? 'GET';
      if (method === 'GET') {
        return Promise.resolve(
          mockResponse(
            mockPage([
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
      }
      return Promise.resolve(mockResponse({ detail: 'Not found' }, 404));
    });

    renderPage();

    expect(await screen.findByText('Fracciones básicas')).toBeInTheDocument();
    expect(screen.getByText('El sistema solar')).toBeInTheDocument();
    expect(screen.getByText('Planificaciones (2)')).toBeInTheDocument();
    // Estados reales del backend (borrador/en_revision/aprobada/archivada),
    // reflejados en el select editable de cada fila.
    expect(screen.getByLabelText('Estado de Fracciones básicas')).toHaveValue('borrador');
    expect(screen.getByLabelText('Estado de El sistema solar')).toHaveValue('aprobada');
  });

  it('renders the empty state when there are no lesson plans', async () => {
    fetchMock.mockResolvedValue(mockResponse(mockPage([])));

    renderPage();

    expect(
      await screen.findByText('Aún no hay planificaciones. Crea la primera para empezar.')
    ).toBeInTheDocument();
  });

  it('renders the error state with a retry action', async () => {
    fetchMock.mockResolvedValue(mockResponse({ detail: 'Error HTTP 500' }, 500));

    renderPage();

    expect(
      await screen.findByText('No se pudieron cargar las planificaciones.')
    ).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Reintentar' })).toBeInTheDocument();
  });

  it('sends the estado filter to the API when it changes', async () => {
    fetchMock.mockResolvedValue(mockResponse(mockPage([])));

    renderPage();
    await screen.findByText('Aún no hay planificaciones. Crea la primera para empezar.');

    fireEvent.change(screen.getByLabelText('Estado'), { target: { value: 'en_revision' } });

    await waitFor(() => {
      const urls = fetchMock.mock.calls.map((call) => String(call[0]));
      expect(urls.some((url) => url.includes('estado=en_revision'))).toBe(true);
    });
  });

  it('sends a PUT with the new estado when the row select changes', async () => {
    fetchMock.mockImplementation((input: unknown, init?: RequestInit) => {
      const method = init?.method ?? 'GET';
      if (method === 'GET') {
        return Promise.resolve(mockResponse(mockPage([mockPlanificacion()])));
      }
      if (method === 'PUT') {
        return Promise.resolve(
          mockResponse(mockPlanificacion({ estado: 'aprobada' }))
        );
      }
      return Promise.resolve(mockResponse({ detail: 'Not found' }, 404));
    });

    renderPage();
    await screen.findByText('Fracciones básicas');

    fireEvent.change(screen.getByLabelText('Estado de Fracciones básicas'), {
      target: { value: 'aprobada' },
    });

    await waitFor(() => {
      const putCall = fetchMock.mock.calls.find((call) => call[1]?.method === 'PUT');
      expect(putCall).toBeDefined();
      expect(String(putCall?.[0])).toContain('/planificaciones/p1');
      expect(JSON.parse(String(putCall?.[1]?.body))).toEqual({ estado: 'aprobada' });
    });
  });

  it('deletes a lesson plan after confirmation', async () => {
    const confirmSpy = jest.spyOn(window, 'confirm').mockReturnValue(true);
    fetchMock.mockImplementation((input: unknown, init?: RequestInit) => {
      const method = init?.method ?? 'GET';
      if (method === 'GET') {
        return Promise.resolve(mockResponse(mockPage([mockPlanificacion()])));
      }
      if (method === 'DELETE') {
        // 204 No Content: text() vacío => apiService devuelve undefined.
        return Promise.resolve({
          ok: true,
          status: 204,
          text: () => Promise.resolve(''),
          json: () => Promise.resolve({}),
        } as unknown as Response);
      }
      return Promise.resolve(mockResponse({ detail: 'Not found' }, 404));
    });

    renderPage();
    await screen.findByText('Fracciones básicas');

    fireEvent.click(screen.getByTitle('Eliminar planificación'));

    await waitFor(() => {
      const deleteCall = fetchMock.mock.calls.find((call) => call[1]?.method === 'DELETE');
      expect(deleteCall).toBeDefined();
      expect(String(deleteCall?.[0])).toContain('/planificaciones/p1');
    });

    confirmSpy.mockRestore();
  });

  it('does not delete when the confirmation is dismissed', async () => {
    const confirmSpy = jest.spyOn(window, 'confirm').mockReturnValue(false);
    fetchMock.mockImplementation((input: unknown, init?: RequestInit) => {
      const method = init?.method ?? 'GET';
      if (method === 'GET') {
        return Promise.resolve(mockResponse(mockPage([mockPlanificacion()])));
      }
      return Promise.resolve(mockResponse({ detail: 'Not found' }, 404));
    });

    renderPage();
    await screen.findByText('Fracciones básicas');

    fireEvent.click(screen.getByTitle('Eliminar planificación'));

    // Esperamos un tick para dar oportunidad a una llamada errónea.
    await waitFor(() => {
      expect(fetchMock).toHaveBeenCalled();
    });
    const deleteCalls = fetchMock.mock.calls.filter((call) => call[1]?.method === 'DELETE');
    expect(deleteCalls).toHaveLength(0);

    confirmSpy.mockRestore();
  });

  it('duplicates a lesson plan', async () => {
    fetchMock.mockImplementation((input: unknown, init?: RequestInit) => {
      const method = init?.method ?? 'GET';
      if (method === 'GET') {
        return Promise.resolve(mockResponse(mockPage([mockPlanificacion()])));
      }
      if (method === 'POST') {
        return Promise.resolve(
          mockResponse(mockPlanificacion({ id: 'p2', titulo: 'Copia de Fracciones básicas' }))
        );
      }
      return Promise.resolve(mockResponse({ detail: 'Not found' }, 404));
    });

    renderPage();
    await screen.findByText('Fracciones básicas');

    fireEvent.click(screen.getByTitle('Duplicar planificación'));

    await waitFor(() => {
      const postCall = fetchMock.mock.calls.find(
        (call) => call[1]?.method === 'POST' && String(call[0]).includes('/duplicate')
      );
      expect(postCall).toBeDefined();
      expect(String(postCall?.[0])).toContain('/planificaciones/p1/duplicate');
    });
  });
});