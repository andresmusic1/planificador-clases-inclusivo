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

// ChatAssistant usa useMutation de React Query; estos tests de layout no
// montan QueryClientProvider, así que se mockea (su comportamiento se cubre
// en components/__tests__/ChatAssistant.test.tsx).
jest.mock('../../components/ChatAssistant', () => {
  return function MockChatAssistant({ open }: { open: boolean }) {
    return <div data-testid="chat-assistant">{open ? 'abierto' : 'cerrado'}</div>;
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

  it('renders the chat assistant panel closed by default', () => {
    renderWithRouter(<AppLayout />);

    expect(screen.getByTestId('chat-assistant')).toHaveTextContent('cerrado');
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