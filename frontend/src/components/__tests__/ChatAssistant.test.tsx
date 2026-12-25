import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import ChatAssistant from '../ChatAssistant';

// Tests del panel Asistente IA (ChatAssistant): bienvenida, envío de mensajes
// contra POST /ai/chat (mock de fetch) y manejo de errores del backend.

function mockResponse(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: () => Promise.resolve(body),
    text: () => Promise.resolve(JSON.stringify(body)),
  } as unknown as Response;
}

function renderChat(open = true) {
  const onClose = jest.fn();
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  render(
    <QueryClientProvider client={queryClient}>
      <ChatAssistant open={open} onClose={onClose} />
    </QueryClientProvider>
  );
  return { onClose };
}

let fetchMock: jest.SpyInstance;

beforeEach(() => {
  fetchMock = jest.spyOn(globalThis, 'fetch').mockImplementation(() =>
    Promise.resolve(mockResponse({}))
  );
});

afterEach(() => {
  fetchMock.mockRestore();
});

describe('ChatAssistant', () => {
  it('no renderiza nada cuando está cerrado', () => {
    renderChat(false);
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });

  it('muestra el mensaje de bienvenida al abrirse', () => {
    renderChat();
    expect(screen.getByRole('dialog')).toBeInTheDocument();
    expect(screen.getByText(/asistente de planificación inclusiva/i)).toBeInTheDocument();
    expect(
      screen.getByPlaceholderText(/escribe tu pregunta/i)
    ).toBeInTheDocument();
  });

  it('envía el mensaje al backend y muestra la respuesta del asistente', async () => {
    fetchMock.mockImplementation((input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);
      if (url.includes('/ai/chat')) {
        const body = JSON.parse(String(init?.body));
        // El historial enviado debe incluir el mensaje del usuario.
        expect(body.messages[body.messages.length - 1]).toEqual({
          role: 'user',
          content: '¿Qué es el DUA?',
        });
        return Promise.resolve(
          mockResponse({
            response: 'El DUA es un marco de diseño universal.',
            provider: 'openai',
          })
        );
      }
      return Promise.resolve(mockResponse({}));
    });

    renderChat();
    const textarea = screen.getByPlaceholderText(/escribe tu pregunta/i);
    fireEvent.change(textarea, { target: { value: '¿Qué es el DUA?' } });
    fireEvent.click(screen.getByRole('button', { name: /enviar/i }));

    // El mensaje del usuario aparece de inmediato.
    expect(screen.getByText('¿Qué es el DUA?')).toBeInTheDocument();

    // Y llega la respuesta del asistente.
    await waitFor(() => {
      expect(
        screen.getByText('El DUA es un marco de diseño universal.')
      ).toBeInTheDocument();
    });

    // Se llamó exactamente una vez al endpoint de chat.
    const chatCalls = fetchMock.mock.calls.filter((call) =>
      String(call[0]).includes('/ai/chat')
    );
    expect(chatCalls).toHaveLength(1);
  });

  it('muestra el error del backend cuando la petición falla', async () => {
    fetchMock.mockImplementation(() =>
      Promise.resolve(mockResponse({ detail: 'servicio no disponible' }, 503))
    );

    renderChat();
    fireEvent.change(screen.getByPlaceholderText(/escribe tu pregunta/i), {
      target: { value: 'hola' },
    });
    fireEvent.click(screen.getByRole('button', { name: /enviar/i }));

    await waitFor(() => {
      expect(screen.getByRole('alert')).toHaveTextContent('servicio no disponible');
    });
  });

  it('normaliza la sangría de respuestas del fallback local', async () => {
    fetchMock.mockImplementation((input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);
      if (url.includes('/ai/chat')) {
        // FallbackAIService.chat devuelve cadenas triple-comilladas indentadas.
        return Promise.resolve(
          mockResponse({
            response: '            Primera línea con sangría.\n\n                Segunda.',
            provider: 'fallback',
          })
        );
      }
      return Promise.resolve(mockResponse({}));
    });

    renderChat();
    fireEvent.change(screen.getByPlaceholderText(/escribe tu pregunta/i), {
      target: { value: '¿Qué es el DUA?' },
    });
    fireEvent.click(screen.getByRole('button', { name: /enviar/i }));

    await waitFor(() => {
      // Se compara el textContent crudo (sin normalizar) de la burbuja hoja,
      // que es lo que permite verificar que la sangría quedó eliminada.
      expect(
        screen.getAllByText(
          (_, element) =>
            element?.textContent === 'Primera línea con sangría.\n\nSegunda.' &&
            element.children.length === 0
        )
      ).toHaveLength(1);
    });
  });

  it('el botón de cierre llama a onClose', () => {
    const { onClose } = renderChat();
    fireEvent.click(screen.getByRole('button', { name: /cerrar asistente/i }));
    expect(onClose).toHaveBeenCalledTimes(1);
  });
});