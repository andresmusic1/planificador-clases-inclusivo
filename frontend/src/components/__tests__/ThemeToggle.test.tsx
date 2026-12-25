import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import ThemeToggle from '../ThemeToggle';
import { THEME_STORAGE_KEY } from '../../utils/theme';

// El selector de apariencia (claro/oscuro/sistema) persiste en localStorage
// y aplica la clase `dark` sobre <html>. jsdom no expone window.matchMedia,
// así que el modo 'system' se resuelve de forma determinista a claro.

function getRadio(name: string): HTMLButtonElement {
  return screen.getByRole('radio', { name }) as HTMLButtonElement;
}

describe('ThemeToggle', () => {
  beforeEach(() => {
    window.localStorage.clear();
    document.documentElement.classList.remove('dark');
  });

  afterEach(() => {
    window.localStorage.clear();
    document.documentElement.classList.remove('dark');
  });

  it('renderiza un radiogroup con las tres opciones de apariencia', () => {
    render(<ThemeToggle />);

    expect(screen.getByRole('radiogroup', { name: 'Apariencia' })).toBeInTheDocument();
    expect(getRadio('Modo claro')).toBeInTheDocument();
    expect(getRadio('Modo oscuro')).toBeInTheDocument();
    expect(getRadio('Seguir el sistema')).toBeInTheDocument();
  });

  it('marca "Seguir el sistema" como opción activa por defecto', () => {
    render(<ThemeToggle />);

    expect(getRadio('Seguir el sistema')).toHaveAttribute('aria-checked', 'true');
    expect(getRadio('Modo claro')).toHaveAttribute('aria-checked', 'false');
    expect(getRadio('Modo oscuro')).toHaveAttribute('aria-checked', 'false');
  });

  it('al elegir modo oscuro aplica la clase dark y persiste la preferencia', () => {
    render(<ThemeToggle />);

    fireEvent.click(getRadio('Modo oscuro'));

    expect(document.documentElement.classList.contains('dark')).toBe(true);
    expect(window.localStorage.getItem(THEME_STORAGE_KEY)).toBe('dark');
    expect(getRadio('Modo oscuro')).toHaveAttribute('aria-checked', 'true');
  });

  it('al elegir modo claro retira la clase dark y persiste la preferencia', () => {
    render(<ThemeToggle />);

    // Primero activamos oscuro para verificar la transición inversa.
    fireEvent.click(getRadio('Modo oscuro'));
    expect(document.documentElement.classList.contains('dark')).toBe(true);

    fireEvent.click(getRadio('Modo claro'));

    expect(document.documentElement.classList.contains('dark')).toBe(false);
    expect(window.localStorage.getItem(THEME_STORAGE_KEY)).toBe('light');
    expect(getRadio('Modo claro')).toHaveAttribute('aria-checked', 'true');
  });

  it('restaura la preferencia guardada al montar', () => {
    window.localStorage.setItem(THEME_STORAGE_KEY, 'dark');
    render(<ThemeToggle />);

    expect(getRadio('Modo oscuro')).toHaveAttribute('aria-checked', 'true');
    expect(document.documentElement.classList.contains('dark')).toBe(true);
  });
});
