import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { ReactQueryDevtools } from '@tanstack/react-query-devtools';
import AppLayout from './layouts/AppLayout';
import RequireAuth from './components/RequireAuth';
import Dashboard from './pages/Dashboard';
import PlanificacionesPage from './pages/PlanificacionesPage';
import NuevaPlanificacionPage from './pages/NuevaPlanificacionPage';
import PlanificacionDetallePage from './pages/PlanificacionDetallePage';
import PlantillasPage from './pages/PlantillasPage';
import ConfiguracionPage from './pages/ConfiguracionPage';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import './App.css';

// Create a client
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
      staleTime: 5 * 60 * 1000, // 5 minutes
    },
  },
});

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <Router>
        <div className="App">
          <Routes>
            {/* Rutas públicas (autenticación) */}
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />

            {/* Rutas protegidas: requieren sesión activa (RequireAuth
                redirige a /login y recuerda el destino pretendido) */}
            <Route element={<RequireAuth />}>
              <Route path="/" element={<AppLayout />}>
                <Route index element={<Dashboard />} />
                <Route path="planificaciones" element={<PlanificacionesPage />} />
                <Route path="planificacion/nueva" element={<NuevaPlanificacionPage />} />
                <Route path="planificacion/:id" element={<PlanificacionDetallePage />} />
                <Route path="plantillas" element={<PlantillasPage />} />
                <Route path="configuracion" element={<ConfiguracionPage />} />
              </Route>
            </Route>

            {/* Cualquier otra ruta -> dashboard (el guard decide) */}
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </div>
      </Router>
      <ReactQueryDevtools initialIsOpen={false} />
    </QueryClientProvider>
  );
}

export default App;
