import React from 'react';
import { render, screen } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import Sidebar from '../Sidebar';

const renderWithRouter = (component: React.ReactElement) => {
  return render(
    <BrowserRouter>
      {component}
    </BrowserRouter>
  );
};

describe('Sidebar', () => {
  it('renders navigation items for teacher role', () => {
    renderWithRouter(<Sidebar userRole="teacher" />);
    
    expect(screen.getByText('Dashboard')).toBeInTheDocument();
    expect(screen.getByText('Nueva Planificación')).toBeInTheDocument();
    expect(screen.getByText('Mis Planificaciones')).toBeInTheDocument();
    expect(screen.getByText('Plantillas')).toBeInTheDocument();
    expect(screen.getByText('Configuración')).toBeInTheDocument();
  });

  it('renders AI assistant button', () => {
    renderWithRouter(<Sidebar />);
    
    expect(screen.getByText('Asistente IA')).toBeInTheDocument();
  });

  it('navigation links have correct href attributes', () => {
    renderWithRouter(<Sidebar />);
    
    const dashboardLink = screen.getByText('Dashboard').closest('a');
    const planificacionesLink = screen.getByText('Mis Planificaciones').closest('a');
    
    expect(dashboardLink).toHaveAttribute('href', '/');
    expect(planificacionesLink).toHaveAttribute('href', '/planificaciones');
  });

  it('has correct accessibility attributes', () => {
    renderWithRouter(<Sidebar />);
    
    const nav = screen.getByRole('navigation');
    expect(nav).toBeInTheDocument();
  });

  it('renders with default teacher role when no role provided', () => {
    renderWithRouter(<Sidebar />);
    
    // Should render all teacher-accessible items
    expect(screen.getByText('Dashboard')).toBeInTheDocument();
    expect(screen.getByText('Nueva Planificación')).toBeInTheDocument();
  });
});