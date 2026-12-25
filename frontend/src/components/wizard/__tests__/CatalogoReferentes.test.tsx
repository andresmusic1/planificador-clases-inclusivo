import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import CatalogoReferentes from '../CatalogoReferentes';
import { ReferenteCatalogo, ReferenteCurricular } from '../../../types';

// Tests del picker del catálogo MEN (EBC/DBA) del wizard paso 1: carga
// perezosa al abrir el panel, filtros (meta + búsqueda con debounce) y
// preselección de referentes con deduplicación.

function mockResponse(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: () => Promise.resolve(body),
    text: () => Promise.resolve(JSON.stringify(body)),
  } as unknown as Response;
}

const META = {
  areas: ['Matemáticas', 'Lenguaje', 'Ciencias Naturales'],
  grados: ['1°', '2°', '3°', '4°', '5°', '6°', '7°', '8°', '9°', '10°', '11°'],
  componentes_por_area: {
    'Matemáticas': ['Numérico', 'Espacial', 'Métrico', 'Aleatorio', 'Variacional'],
    'Lenguaje': ['Producción', 'Comprensión', 'Literatura', 'Medios y Ética'],
    'Ciencias Naturales': ['Entorno Vivo', 'Entorno Físico', 'Biología', 'Química', 'Física'],
  },
};

const EBC_FRACCIONES: ReferenteCatalogo = {
  tipo: 'ebc',
  area: 'Matemáticas',
  grado: '5°',
  ciclo: '4°-5°',
  componente: 'Numérico',
  codigo: null,
  descripcion: 'Interpreto y expreso fracciones en contextos de medida y reparto.',
};

const DBA_3: ReferenteCatalogo = {
  tipo: 'dba',
  area: 'Matemáticas',
  grado: '5°',
  ciclo: '4°-5°',
  componente: 'Numérico',
  codigo: 'DBA 3',
  descripcion: 'Comprendo el número fraccionario como resultado de una partición.',
};

const EBC_REFERENTE_ESPERADO = {
  tipo_referente: 'ebc' as const,
  area: 'Matemáticas',
  grado: '5°',
  codigo: null,
  descripcion: EBC_FRACCIONES.descripcion,
};

function renderPicker(referentesActuales: ReferenteCurricular[] = []) {
  const onAgregar = jest.fn();
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  render(
    <QueryClientProvider client={queryClient}>
      <CatalogoReferentes
        referentesActuales={referentesActuales}
        onAgregar={onAgregar}
      />
    </QueryClientProvider>
  );
  return { onAgregar };
}

let fetchMock: jest.SpyInstance;

beforeEach(() => {
  fetchMock = jest
    .spyOn(globalThis, 'fetch')
    .mockImplementation((input: RequestInfo | URL) => {
      const url = String(input);
      if (url.includes('/referentes/meta')) {
        return Promise.resolve(mockResponse(META));
      }
      if (url.includes('/referentes/')) {
        // La búsqueda "fracciones" devuelve solo el EBC (simula el filtrado).
        const body = url.includes('search=fracciones')
          ? [EBC_FRACCIONES]
          : [EBC_FRACCIONES, DBA_3];
        return Promise.resolve(mockResponse(body));
      }
      return Promise.resolve(mockResponse({ detail: 'no encontrado' }, 404));
    });
});

afterEach(() => {
  fetchMock.mockRestore();
});

describe('CatalogoReferentes', () => {
  it('empieza colapsado y no consulta el catálogo hasta que se abre', () => {
    renderPicker();

    const toggle = screen.getByRole('button', { name: /Buscar en el catálogo MEN/ });
    expect(toggle).toHaveAttribute('aria-expanded', 'false');
    expect(
      fetchMock.mock.calls.some(([url]) => String(url).includes('/referentes'))
    ).toBe(false);

    fireEvent.click(toggle);
    expect(toggle).toHaveAttribute('aria-expanded', 'true');
  });

  it('al abrir carga los filtros desde /meta y lista los referentes', async () => {
    renderPicker();

    fireEvent.click(screen.getByRole('button', { name: /Buscar en el catálogo MEN/ }));

    // Selectores de área y grado poblados desde la meta.
    const areaSelect = await screen.findByLabelText('Filtrar por área');
    await waitFor(() =>
      expect(
        screen.getByRole('option', { name: 'Lenguaje' })
      ).toBeInTheDocument()
    );
    expect(areaSelect).toBeInTheDocument();

    expect(await screen.findByText(/2 referentes encontrados/)).toBeInTheDocument();
    expect(screen.getByText(EBC_FRACCIONES.descripcion)).toBeInTheDocument();
    expect(screen.getByText(DBA_3.descripcion)).toBeInTheDocument();
  });

  it('la búsqueda con debounce filtra el catálogo', async () => {
    renderPicker();

    fireEvent.click(screen.getByRole('button', { name: /Buscar en el catálogo MEN/ }));
    await screen.findByText(/2 referentes encontrados/);

    fireEvent.change(screen.getByLabelText('Buscar en el catálogo MEN'), {
      target: { value: 'fracciones' },
    });

    // Tras el debounce se pide el catálogo con el filtro de búsqueda…
    await waitFor(() =>
      expect(
        fetchMock.mock.calls.some(([url]) => String(url).includes('search=fracciones'))
      ).toBe(true)
    );
    // …y solo queda el resultado coincidente.
    expect(await screen.findByText(/1 referente encontrado\b/)).toBeInTheDocument();
    expect(screen.queryByText(DBA_3.descripcion)).not.toBeInTheDocument();
  });

  it('al pulsar Agregar presecciona el referente del catálogo', async () => {
    const { onAgregar } = renderPicker();

    fireEvent.click(screen.getByRole('button', { name: /Buscar en el catálogo MEN/ }));
    await screen.findByText(/2 referentes encontrados/);

    fireEvent.click(screen.getAllByRole('button', { name: /^Agregar referente:/ })[0]);

    expect(onAgregar).toHaveBeenCalledWith(EBC_REFERENTE_ESPERADO);
  });

  it('marca como agregado un referente que ya está en la planificación', async () => {
    const yaAgregado: ReferenteCurricular = {
      ...EBC_REFERENTE_ESPERADO,
    };
    renderPicker([yaAgregado]);

    fireEvent.click(screen.getByRole('button', { name: /Buscar en el catálogo MEN/ }));
    await screen.findByText(/2 referentes encontrados/);

    expect(
      screen.getByRole('button', { name: /Referente ya agregado:/ })
    ).toBeDisabled();
    // El DBA todavía no está agregado y sigue disponible.
    expect(
      screen.getByRole('button', { name: /^Agregar referente:/ })
    ).toBeEnabled();
  });

  it('al elegir un área habilita el selector de componentes de esa área', async () => {
    renderPicker();

    fireEvent.click(screen.getByRole('button', { name: /Buscar en el catálogo MEN/ }));

    // Esperar a que la meta cargue las opciones de área: cambiar un select
    // antes de que exista la opción dejaría su valor en ''.
    await screen.findByRole('option', { name: 'Lenguaje' });

    // Sin área: el selector de componentes está deshabilitado.
    const componenteDeshabilitado = screen.getByLabelText('Filtrar por componente');
    expect(componenteDeshabilitado).toBeDisabled();

    fireEvent.change(screen.getByLabelText('Filtrar por área'), {
      target: { value: 'Lenguaje' },
    });

    await waitFor(() =>
      expect(screen.getByLabelText('Filtrar por componente')).toBeEnabled()
    );
    expect(screen.getByRole('option', { name: 'Literatura' })).toBeInTheDocument();
  });
});
