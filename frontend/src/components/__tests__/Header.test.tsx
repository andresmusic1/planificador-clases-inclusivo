import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import Header from '../Header';
import { apiService } from '../../services/api';
import { User } from '../../types';

// El Header ahora es autocontenido (useAuth + useNavigate), así que se
// renderiza dentro de QueryClientProvider + MemoryRouter. La sesión se
// controla a través del singleton apiService (tokens en localStorage).

const mockUser: User = {
  id: '1',
  email: 'test@example.com',
  username: 'testuser',
  full_name: 'Test User',
  role: 'teacher',
  status: 'active',
  subject_areas: [],
  grade_levels: [],
  is_email_verified: false,
  fecha_creacion: '2024-01-01T00:00:00',
  fecha_modificacion: '2024-01-01T00:00:00',
};

const TEST_TOKENS = {
  access_token: 'test-access-token',
  refresh_token: 'test-refresh-token',
  token_type: 'bearer',
};

function renderHeader(user?: User) {
  const queryClient = new QueryClient({
    defaultOptions: {
      // staleTime Infinity + datos sembrados => la query de usuario no
      // refetcha y el test no depende del stub de fetch.
      queries: { retry: false, staleTime: Infinity },
      mutations: { retry: false },
    },
  });
  if (user) {
    queryClient.setQueryData(['user'], user);
  }

  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter>
        <Header />
      </MemoryRouter>
    </QueryClientProvider>
  );
}

beforeEach(() => {
  apiService.clearToken();
});

afterEach(() => {
  apiService.clearToken();
});

describe('Header', () => {
  it('renders application title', () => {
    renderHeader();

    expect(screen.getByText('Planificador de Clases Inclusivo')).toBeInTheDocument();
  });

  it('renders login and register links when there is no session', () => {
    renderHeader();

    const loginLink = screen.getByRole('link', { name: 'Iniciar Sesión' });
    const registerLink = screen.getByRole('link', { name: 'Registrarse' });
    expect(loginLink).toHaveAttribute('href', '/login');
    expect(registerLink).toHaveAttribute('href', '/register');
  });

  it('renders user information and logout button when authenticated', () => {
    apiService.setTokens(TEST_TOKENS);
    renderHeader(mockUser);

    expect(screen.getByText('Test User')).toBeInTheDocument();
    expect(screen.getByText('teacher')).toBeInTheDocument();
    expect(
      screen.getByRole('button', { name: 'Cerrar Sesión' })
    ).toBeInTheDocument();
    expect(screen.queryByRole('link', { name: 'Iniciar Sesión' })).not.toBeInTheDocument();
  });

  it('displays user initial in avatar when authenticated', () => {
    apiService.setTokens(TEST_TOKENS);
    renderHeader({ ...mockUser, full_name: 'María González' });

    expect(screen.getByText('M')).toBeInTheDocument();
  });

  it('clears the session and shows public links after logout', async () => {
    apiService.setTokens(TEST_TOKENS);
    renderHeader(mockUser);

    fireEvent.click(screen.getByRole('button', { name: 'Cerrar Sesión' }));

    // El logout descarta los tokens localmente (aunque la llamada al
    // servidor falle, lo hace con el stub de fetch).
    await waitFor(() => {
      expect(apiService.isAuthenticated()).toBe(false);
    });
    expect(
      await screen.findByRole('link', { name: 'Iniciar Sesión' })
    ).toBeInTheDocument();
  });

  it('has correct accessibility attributes', () => {
    renderHeader();

    const header = screen.getByRole('banner');
    expect(header).toBeInTheDocument();
  });

  it('links to the aulasonido.blog portal in a new tab', () => {
    renderHeader();

    const portalLink = screen.getByRole('link', { name: /ir a aulasonido/i });
    expect(portalLink).toHaveAttribute('href', 'https://aulasonido.blog');
    expect(portalLink).toHaveAttribute('target', '_blank');
    expect(portalLink).toHaveAttribute('rel', 'noopener noreferrer');
  });

  it('shows the portal link even when authenticated', () => {
    apiService.setTokens(TEST_TOKENS);
    renderHeader(mockUser);

    expect(
      screen.getByRole('link', { name: /ir a aulasonido/i })
    ).toBeInTheDocument();
  });
});