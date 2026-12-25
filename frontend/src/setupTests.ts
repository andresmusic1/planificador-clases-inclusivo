// jest-dom adds custom jest matchers for asserting on DOM nodes.
// allows you to do things like:
// expect(element).toHaveTextContent(/react/i)
// learn more: https://github.com/testing-library/jest-dom
import '@testing-library/jest-dom';

// Polyfill para react-router-dom v7: jest-environment-jsdom de Jest 27
// (CRA 5) no expone TextEncoder/TextDecoder como globales, y react-router
// instancia `new TextEncoder()` al cargarse (lib/server-runtime/crypto.ts),
// por lo que cualquier test que importe react-router-dom falla con
// "ReferenceError: TextEncoder is not defined" sin este polyfill.
// Se asigna vía Object.assign(globalThis, ...) para evitar el conflicto de
// tipos entre las clases de Node ('util') y las del DOM (lib.dom).
import { TextDecoder, TextEncoder } from 'util';

Object.assign(globalThis, { TextEncoder, TextDecoder });

// Stub de fetch: jest-environment-jsdom de Jest 27 (CRA 5) no expone fetch.
// Sin stub, cualquier componente que haga una petición vía apiService
// (p. ej. la query de usuario de useAuth) lanzaría ReferenceError. Se
// instala un stub determinista que rechaza, de modo que React Query termine
// en estado de error sin llamadas de red reales; los tests individuales
// pueden sobrescribir la implementación con jest.spyOn(globalThis, 'fetch').
Object.defineProperty(globalThis, 'fetch', {
  value: jest.fn(() =>
    Promise.reject(
      new Error('fetch no está disponible en las pruebas (stub por defecto de setupTests)')
    )
  ),
  writable: true,
  configurable: true,
});
