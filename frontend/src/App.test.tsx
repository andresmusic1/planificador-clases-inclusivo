import React from 'react';
import { render, screen, cleanup, within } from '@testing-library/react';
import App from './App';
import { apiService } from './services/api';

// Pruebas del componente App con su enrutado real (BrowserRouter de
// react-router-dom v7). Antes este archivo era el boilerplate de CRA
// ("learn react link"), que ya no corresponde a la aplicación.
//
// Desde C1 las rutas de la aplicación están protegidas por RequireAuth:
// los tests que renderizan contenido protegido deben fijar una sesión
// (apiService.setTokens) antes de renderizar; sin sesión, App redirige a
// /login. El singleton apiService lee los tokens de localStorage en su
// constructor, por lo que el estado se controla con setTokens/clearToken.

const TEST_TOKENS = {
  access_token: 'test-access-token',
  refresh_token: 'test-refresh-token',
  token_type: 'bearer',
};

const authenticate = () => apiService.setTokens(TEST_TOKENS);

// Restablece la URL de jsdom y la sesión entre pruebas: el test de
// enrutado usa history.pushState y no debe afectar a las demás pruebas.
afterEach(() => {
  cleanup();
  apiService.clearToken();
  window.history.pushState({}, '', '/');
});

describe('App', () => {
  it('redirects unauthenticated users to the login page', () => {
    render(<App />);

    // El guard redirige a /login: se ve el formulario, no el dashboard.
    expect(
      screen.getByRole('heading', { name: 'Iniciar Sesión' })
    ).toBeInTheDocument();
    expect(screen.queryByRole('heading', { name: 'Dashboard' })).not.toBeInTheDocument();
  });

  it('renders the login form on the /login route', () => {
    window.history.pushState({}, '', '/login');

    render(<App />);

    expect(
      screen.getByRole('heading', { name: 'Iniciar Sesión' })
    ).toBeInTheDocument();
    expect(
      screen.getByLabelText(/usuario o correo electrónico/i)
    ).toBeInTheDocument();
    expect(screen.getByLabelText(/^contraseña$/i)).toBeInTheDocument();
  });

  it('renders the register form on the /register route', () => {
    window.history.pushState({}, '', '/register');

    render(<App />);

    expect(screen.getByRole('heading', { name: 'Crear Cuenta' })).toBeInTheDocument();
    expect(screen.getByLabelText(/nombre completo/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/^correo electrónico$/i)).toBeInTheDocument();
  });

  it('renders the application layout with header and sidebar for an authenticated user', () => {
    authenticate();
    render(<App />);

    // Header (título de la aplicación)
    expect(
      screen.getByText('Planificador de Clases Inclusivo')
    ).toBeInTheDocument();

    // Sidebar (navegación principal). Se acota al <nav> porque "Plantillas"
    // también aparece como tarjeta de estadísticas en el Dashboard.
    const nav = screen.getByRole('navigation');
    expect(within(nav).getByText('Mis Planificaciones')).toBeInTheDocument();
    expect(within(nav).getByText('Plantillas')).toBeInTheDocument();
    expect(within(nav).getByText('Configuración')).toBeInTheDocument();
  });

  it('renders the dashboard on the default route', () => {
    authenticate();
    render(<App />);

    expect(screen.getByRole('heading', { name: 'Dashboard' })).toBeInTheDocument();
    expect(
      screen.getByText(
        /Bienvenido al Planificador de Clases Inclusivo/
      )
    ).toBeInTheDocument();
  });

  it('renders the lesson plans page on the /planificaciones route', () => {
    // BrowserRouter lee window.location al montar: cambiamos la URL antes
    // de renderizar para probar el enrutado sin depender de interacciones.
    authenticate();
    window.history.pushState({}, '', '/planificaciones');

    render(<App />);

    expect(
      screen.getByText('Gestiona todas tus planificaciones de clase en un solo lugar.')
    ).toBeInTheDocument();
  });

  it('renders the templates page on the /plantillas route', () => {
    authenticate();
    window.history.pushState({}, '', '/plantillas');

    render(<App />);

    expect(
      screen.getByText('Explora y utiliza plantillas prediseñadas para acelerar tu planificación.')
    ).toBeInTheDocument();
  });

  it('navigation links point to the expected routes', () => {
    authenticate();
    render(<App />);

    const nav = screen.getByRole('navigation');
    const planificacionesLink = within(nav)
      .getByText('Mis Planificaciones')
      .closest('a');
    const plantillasLink = within(nav).getByText('Plantillas').closest('a');

    expect(planificacionesLink).toHaveAttribute('href', '/planificaciones');
    expect(plantillasLink).toHaveAttribute('href', '/plantillas');
  });
});