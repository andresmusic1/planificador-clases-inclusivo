import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { apiService } from '../services/api';
import { RegisterPayload, User } from '../types';

// Contrato real del backend (backend/app/api/v1/endpoints/auth.py):
// - POST /auth/login devuelve SOLO tokens ({ access_token, refresh_token });
//   el usuario se obtiene después con GET /auth/me.
// - POST /auth/register crea el usuario (201) pero NO devuelve tokens: para
//   dejar la sesión lista, tras registrar se inicia sesión automáticamente.
// - POST /auth/logout no mantiene estado en el servidor; el cliente descarta
//   los tokens siempre, haya fallado la llamada o no.
export const useAuth = () => {
  const queryClient = useQueryClient();

  // Usuario actual (GET /auth/me). Solo se consulta si hay token en storage.
  const { data: user } = useQuery<User>({
    queryKey: ['user'],
    queryFn: () => apiService.getCurrentUser(),
    enabled: apiService.isAuthenticated(),
    retry: false,
  });

  const loginMutation = useMutation({
    mutationFn: async ({
      usernameOrEmail,
      password,
    }: {
      usernameOrEmail: string;
      password: string;
    }) => {
      const tokens = await apiService.login(usernameOrEmail, password);
      apiService.setTokens(tokens);
      return apiService.getCurrentUser();
    },
    onSuccess: (loggedInUser) => {
      queryClient.setQueryData(['user'], loggedInUser);
    },
  });

  const registerMutation = useMutation({
    mutationFn: async (payload: RegisterPayload) => {
      await apiService.register(payload);
      // El registro no devuelve tokens: iniciar sesión automáticamente con
      // las mismas credenciales para dejar la sesión lista.
      const tokens = await apiService.login(payload.email, payload.password);
      apiService.setTokens(tokens);
      return apiService.getCurrentUser();
    },
    onSuccess: (registeredUser) => {
      queryClient.setQueryData(['user'], registeredUser);
    },
  });

  const logoutMutation = useMutation({
    mutationFn: async () => {
      if (apiService.isAuthenticated()) {
        // El logout del servidor es solo simbólico; un fallo de red no debe
        // impedir el cierre de sesión local.
        await apiService.logout().catch(() => undefined);
      }
      apiService.clearToken();
    },
    onSuccess: () => {
      queryClient.clear();
    },
  });

  const refreshTokenMutation = useMutation({
    mutationFn: async () => {
      const storedRefreshToken = apiService.getRefreshToken();
      if (!storedRefreshToken) {
        throw new Error('No hay refresh token disponible');
      }
      return apiService.refreshToken(storedRefreshToken);
    },
    onSuccess: (tokens) => {
      apiService.setTokens(tokens);
    },
  });

  return {
    user,
    isAuthenticated: apiService.isAuthenticated(),
    login: loginMutation.mutate,
    register: registerMutation.mutate,
    logout: logoutMutation.mutate,
    refreshToken: refreshTokenMutation.mutate,
    isLoggingIn: loginMutation.isPending,
    isRegistering: registerMutation.isPending,
    isLoggingOut: logoutMutation.isPending,
    loginError: loginMutation.error,
    registerError: registerMutation.error,
    logoutError: logoutMutation.error,
  };
};
