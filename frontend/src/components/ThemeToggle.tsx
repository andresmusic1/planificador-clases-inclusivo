import React from 'react';
import useTheme from '../hooks/useTheme';
import { ThemeMode } from '../utils/theme';

// =============================================================================
// ThemeToggle: selector de apariencia (claro / oscuro / sistema).
//
// Control segmentado de tres botones-icone. Cada opción es un `radio` dentro
// de un `radiogroup` con etiqueta accesible; la opción activa se resalta. La
// elección se persiste vía useTheme (localStorage) y aplica la clase `dark`
// sobre <html>, que consume la variante `dark:` de Tailwind v4.
// =============================================================================

interface ThemeOption {
  value: ThemeMode;
  label: string;
  icon: React.ReactElement;
}

const sunIcon = (
  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
    <path
      strokeLinecap="round"
      strokeLinejoin="round"
      strokeWidth={2}
      d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z"
    />
  </svg>
);

const moonIcon = (
  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
    <path
      strokeLinecap="round"
      strokeLinejoin="round"
      strokeWidth={2}
      d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z"
    />
  </svg>
);

const systemIcon = (
  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
    <path
      strokeLinecap="round"
      strokeLinejoin="round"
      strokeWidth={2}
      d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"
    />
  </svg>
);

const OPTIONS: ThemeOption[] = [
  { value: 'light', label: 'Modo claro', icon: sunIcon },
  { value: 'dark', label: 'Modo oscuro', icon: moonIcon },
  { value: 'system', label: 'Seguir el sistema', icon: systemIcon },
];

const ThemeToggle: React.FC = () => {
  const { mode, setMode } = useTheme();

  return (
    <div
      role="radiogroup"
      aria-label="Apariencia"
      className="flex items-center gap-0.5 p-0.5 rounded-lg bg-gray-100 dark:bg-gray-800 border border-gray-200 dark:border-gray-700"
    >
      {OPTIONS.map((option) => {
        const isActive = mode === option.value;
        return (
          <button
            key={option.value}
            type="button"
            role="radio"
            aria-checked={isActive}
            aria-label={option.label}
            title={option.label}
            onClick={() => setMode(option.value)}
            className={`p-1.5 rounded-md transition-colors focus:outline-none focus:ring-2 focus:ring-primary-500 ${
              isActive
                ? 'bg-white text-primary-600 shadow-sm dark:bg-gray-700 dark:text-primary-400'
                : 'text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200'
            }`}
          >
            {option.icon}
          </button>
        );
      })}
    </div>
  );
};

export default ThemeToggle;