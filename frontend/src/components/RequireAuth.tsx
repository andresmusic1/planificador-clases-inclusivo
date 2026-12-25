import React from 'react';
import { Navigate, Outlet, useLocation } from 'react-router-dom';
import { apiService } from '../services/api';

/**
 * Guard de rutas autenticadas.
 *
 * Verifica el access token en storage de forma síncrona (singleton
 * apiService). Si no hay sesión, redirige a /login preservando el destino
 * pretendido en location.state para que LoginPage pueda devolver al usuario
 * allí después de autenticarse.
 *
 * La verificación se hace en cada render (no por suscripción) porque los
 * tokens viven en localStorage y no son reactivos; en los flujos de
 * login/logout la navegación ocurre justo después de fijar/limpiar el
 * token, por lo que el guard se reevalúa al montar el árbol protegido.
 */
const RequireAuth: React.FC = () => {
  const location = useLocation();

  if (!apiService.isAuthenticated()) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  return <Outlet />;
};

export default RequireAuth;