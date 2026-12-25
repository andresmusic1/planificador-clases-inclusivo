import React from 'react';
import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import PlantillasPage from '../PlantillasPage';
import { PaginatedResponse, PlantillaResumen } from '../../types';

// Tests de la página de plantillas conectada a la API real (C4). El fetch
// global se mockea para simular GET /plantillas/ paginado con filtros.

const mockPlantilla = (
  overrides: Partial<PlantillaResumen> = {}
): PlantillaResumen => ({
  id: 't1',
  nombre: 'Plantilla de Proyecto Matemáticas',
  descripcion: 'Plantilla completa para proyectos con enfoque DUA.',
  area_conocimiento: 'Matemáticas',
  grado: '5°',
  tipo: 'proyecto',
  etiquetas: ['dua', 'proyecto'],
  popularidad: 42,
  creador_id: null,
  es_oficial: true,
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

function mockPageOf(items: PlantillaResumen[]): PaginatedResponse<PlantillaResumen> {
  return {
    items,
    total: items.length,
    page: 1,
    size: 9,
    pages: 1,
  };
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
        <PlantillasPage />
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

describe('PlantillasPage', () => {
  it('renders the templates returned by the API', async () => {
    fetchMock.mockResolvedValue(
      mockResponse(
        mockPageOf([
          mockPlantilla(),
          mockPlantilla({
            id: 't2',
            nombre: 'Lectura Comprensiva',
            area_conocimiento: 'Lenguaje',
            grado: '4°',
            tipo: 'especifica',
            etiquetas: ['lectura'],
            es_oficial: false,
            popularidad: 7,
          }),
        ])
      )
    );

    renderPage();

    expect(
      await screen.findByText('Plantilla de Proyecto Matemáticas')
    ).toBeInTheDocument();
    expect(screen.getByText('Lectura Comprensiva')).toBeInTheDocument();
    expect(screen.getByText('Plantillas (2)')).toBeInTheDocument();
    // Badges reales: área, oficial y tipo (etiquetas + popularidad).
    // 'Proyecto'/'Específica' también aparecen como <option> del filtro
    // Tipo, por eso se usa getAllByText: una opción + un chip por tarjeta.
    expect(screen.getByText('Matemáticas')).toBeInTheDocument();
    expect(screen.getByText('Oficial')).toBeInTheDocument();
    expect(screen.getAllByText('Proyecto')).toHaveLength(2);
    expect(screen.getAllByText('Específica')).toHaveLength(2);
    expect(screen.getByText('dua')).toBeInTheDocument();
    expect(screen.getByText('42')).toBeInTheDocument();
  });

  it('renders the empty state when there are no templates', async () => {
    fetchMock.mockResolvedValue(mockResponse(mockPageOf([])));

    renderPage();

    expect(await screen.findByText('Aún no hay plantillas disponibles.')).toBeInTheDocument();
  });

  it('renders the error state with a retry action', async () => {
    fetchMock.mockResolvedValue(mockResponse({ detail: 'Error HTTP 500' }, 500));

    renderPage();

    expect(await screen.findByText('No se pudieron cargar las plantillas.')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Reintentar' })).toBeInTheDocument();
  });

  it('sends the tipo filter to the API when it changes', async () => {
    fetchMock.mockResolvedValue(mockResponse(mockPageOf([])));

    renderPage();
    await screen.findByText('Aún no hay plantillas disponibles.');

    fireEvent.change(screen.getByLabelText('Tipo'), { target: { value: 'adaptada' } });

    await waitFor(() => {
      const urls = fetchMock.mock.calls.map((call) => String(call[0]));
      expect(urls.some((url) => url.includes('tipo=adaptada'))).toBe(true);
    });
  });

  it('sends solo_oficiales when the checkbox is checked', async () => {
    fetchMock.mockResolvedValue(mockResponse(mockPageOf([])));

    renderPage();
    await screen.findByText('Aún no hay plantillas disponibles.');

    fireEvent.click(screen.getByLabelText('Solo oficiales'));

    await waitFor(() => {
      const urls = fetchMock.mock.calls.map((call) => String(call[0]));
      expect(urls.some((url) => url.includes('solo_oficiales=true'))).toBe(true);
    });
  });

  it('clears the filters on request', async () => {
    fetchMock.mockResolvedValue(mockResponse(mockPageOf([])));

    renderPage();
    await screen.findByText('Aún no hay plantillas disponibles.');

    fireEvent.change(screen.getByLabelText('Área de Conocimiento'), {
      target: { value: 'Matemáticas' },
    });

    // Esperamos el debounce de la búsqueda y el refetch con filtro
    await waitFor(() => {
      const urls = fetchMock.mock.calls.map((call) => String(call[0]));
      expect(urls.some((url) => url.includes('area_conocimiento=Matem'))).toBe(true);
    });

    fireEvent.click(screen.getByRole('button', { name: 'Limpiar filtros' }));

    await waitFor(() => {
      const urls = fetchMock.mock.calls.map((call) => String(call[0]));
      // Tras limpiar, la última llamada no debe llevar filtros
      const lastUrl = urls[urls.length - 1];
      expect(lastUrl).not.toContain('area_conocimiento=');
      expect(lastUrl).not.toContain('tipo=');
    });
  });
});