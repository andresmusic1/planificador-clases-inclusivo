import React, { useEffect, useRef, useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { apiService } from '../services/api';
import { ChatMessage } from '../types';

// Panel de chat del Asistente IA: consume POST /ai/chat (backend
// app/api/v1/endpoints/ai.py). Sin OPENAI_API_KEY el backend responde con el
// fallback local (reglas DUA / Decreto 1421); con clave configurada, con el
// LLM real — el contrato es el mismo, por aquí no cambia nada.

interface ChatAssistantProps {
  open: boolean;
  onClose: () => void;
}

const MENSAJE_BIENVENIDA: ChatMessage = {
  role: 'assistant',
  content:
    '¡Hola! Soy el asistente de planificación inclusiva. Puedo ayudarte con ' +
    'conceptos de DUA, el Decreto 1421, ajustes razonables y diseño de ' +
    'actividades inclusivas. ¿Qué necesitas?',
};

// El fallback local (FallbackAIService.chat) devuelve texto con sangría por
// las cadenas triple-comilladas; se normaliza para que se vea bien en el
// burbuja con whitespace-pre-wrap.
function normalizarRespuesta(text: string): string {
  return text
    .split('\n')
    .map((linea) => linea.trim())
    .join('\n')
    .replace(/\n{3,}/g, '\n\n')
    .trim();
}

const ChatAssistant: React.FC<ChatAssistantProps> = ({ open, onClose }) => {
  const [messages, setMessages] = useState<ChatMessage[]>([MENSAJE_BIENVENIDA]);
  const [input, setInput] = useState('');
  const [error, setError] = useState<string | null>(null);
  const listRef = useRef<HTMLDivElement>(null);

  const chatMutation = useMutation({
    mutationFn: (history: ChatMessage[]) => apiService.chat(history),
    onSuccess: (data, history) => {
      setMessages([
        ...history,
        { role: 'assistant', content: normalizarRespuesta(data.response) },
      ]);
    },
    onError: (err: Error) => {
      setError(err.message);
    },
  });

  // Auto-scroll al final de la conversación.
  useEffect(() => {
    if (listRef.current) {
      listRef.current.scrollTop = listRef.current.scrollHeight;
    }
  }, [messages, chatMutation.isPending, open]);

  if (!open) {
    return null;
  }

  const enviar = () => {
    const text = input.trim();
    if (!text || chatMutation.isPending) {
      return;
    }
    setError(null);
    const history: ChatMessage[] = [...messages, { role: 'user', content: text }];
    setMessages(history);
    setInput('');
    chatMutation.mutate(history);
  };

  const onKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      enviar();
    }
  };

  return (
    <div
      role="dialog"
      aria-label="Asistente IA"
      className="fixed inset-y-0 right-0 z-50 flex w-full max-w-md flex-col border-l border-gray-200 bg-white shadow-2xl dark:border-gray-800 dark:bg-gray-900"
    >
      {/* Encabezado */}
      <div className="flex items-center justify-between border-b border-gray-200 px-4 py-3 dark:border-gray-800">
        <div className="flex items-center space-x-2">
          <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-secondary-100 text-secondary-700 dark:bg-secondary-900/40 dark:text-secondary-300">
            <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M8 10h.01M12 10h.01M16 10h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z"
              />
            </svg>
          </span>
          <h2 className="text-sm font-semibold text-gray-900 dark:text-gray-100">
            Asistente IA
          </h2>
        </div>
        <button
          type="button"
          onClick={onClose}
          aria-label="Cerrar asistente"
          className="rounded-lg p-1.5 text-gray-500 hover:bg-gray-100 hover:text-gray-700 dark:text-gray-400 dark:hover:bg-gray-800 dark:hover:text-gray-200"
        >
          <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>

      {/* Conversación */}
      <div ref={listRef} className="flex-1 space-y-3 overflow-y-auto p-4">
        {messages.map((msg, idx) => (
          <div
            key={idx}
            className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[85%] whitespace-pre-wrap rounded-2xl px-3 py-2 text-sm ${
                msg.role === 'user'
                  ? 'rounded-br-sm bg-primary-600 text-white'
                  : 'rounded-bl-sm bg-gray-100 text-gray-800 dark:bg-gray-800 dark:text-gray-200'
              }`}
            >
              {msg.content}
            </div>
          </div>
        ))}
        {chatMutation.isPending && (
          <div className="flex justify-start">
            <div className="rounded-2xl rounded-bl-sm bg-gray-100 px-3 py-2 text-sm text-gray-500 animate-pulse dark:bg-gray-800 dark:text-gray-400">
              Escribiendo…
            </div>
          </div>
        )}
        {error && (
          <div
            role="alert"
            className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700 dark:border-red-900/40 dark:bg-red-900/30 dark:text-red-300"
          >
            {error}
          </div>
        )}
      </div>

      {/* Entrada */}
      <div className="border-t border-gray-200 p-3 dark:border-gray-800">
        <div className="flex items-end space-x-2">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={onKeyDown}
            rows={1}
            placeholder="Escribe tu pregunta… (Enter para enviar)"
            aria-label="Mensaje para el asistente"
            className="flex-1 resize-none rounded-lg border border-gray-300 px-3 py-2 text-sm text-gray-900 placeholder-gray-400 focus:border-primary-500 focus:ring-2 focus:ring-primary-500 dark:border-gray-600 dark:bg-gray-800 dark:text-gray-100 dark:placeholder-gray-500"
          />
          <button
            type="button"
            onClick={enviar}
            disabled={!input.trim() || chatMutation.isPending}
            className="rounded-lg bg-primary-600 px-3 py-2 text-sm font-medium text-white hover:bg-primary-700 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {chatMutation.isPending ? '…' : 'Enviar'}
          </button>
        </div>
        <p className="mt-2 text-[11px] text-gray-400 dark:text-gray-500">
          Verifica la información pedagógica antes de usarla en tus clases.
        </p>
      </div>
    </div>
  );
};

export default ChatAssistant;