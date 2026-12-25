import React from 'react';
import { render, screen } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import AppLayout from '../AppLayout';

// Mock the child components
jest.mock('../../components/Header', () => {
  return function MockHeader() {
    return <div data-testid="header">Header</div>;
  };
});

jest.mock('../../components/Sidebar', () => {
  return function MockSidebar() {
    return <div data-testid="sidebar">Sidebar</div>;
  };
});

const renderWithRouter = (component: React.ReactElement) => {
  return render(
    <BrowserRouter>
      {component}
    </BrowserRouter>
  );
};

describe('AppLayout', () => {
  it('renders header and sidebar components', () => {
    renderWithRouter(<AppLayout />);
    
    expect(screen.getByTestId('header')).toBeInTheDocument();
    expect(screen.getByTestId('sidebar')).toBeInTheDocument();
  });

  it('renders children when provided', () => {
    const testChild = <div data-testid="test-child">Test Child</div>;
    
    renderWithRouter(<AppLayout>{testChild}</AppLayout>);
    
    expect(screen.getByTestId('test-child')).toBeInTheDocument();
  });

  it('has correct CSS classes for layout structure', () => {
    const { container } = renderWithRouter(<AppLayout />);
    
    // Check main container has min-height and background
    const mainContainer = container.firstChild as HTMLElement;
    expect(mainContainer).toHaveClass('min-h-screen', 'bg-gray-50');
    
    // Check main content area has correct classes
    const mainContent = container.querySelector('main');
    expect(mainContent).toHaveClass('flex-1', 'p-6', 'ml-64');
  });
});