import { useCallback, useEffect, useState } from 'react';
import {
  DEFAULT_THEME_MODE,
  DARK_MEDIA_QUERY,
  ThemeMode,
  applyThemeMode,
  getStoredThemeMode,
  storeThemeMode,
  systemPrefersDark,
} from '../utils/theme';

/**
 * Hook de apariencia (claro / oscuro / sistema).
 *
 * Mantiene el modo elegido (persistido en localStorage), reacciona a los
 * cambios de la preferencia del sistema operativo cuando el modo es
 * 'system', y aplica la clase `dark` sobre <html>. El estado derivado `isDark`
 * indica el tema efectivo en este momento.
 *
 * Compatible con jsdom (Jest 27 / CRA 5), donde `window.matchMedia` puede no
 * existir: en ese caso `systemPrefersDark` devuelve false de forma
 * determinista y no se registra ningún listener.
 */
export function useTheme(): {
  mode: ThemeMode;
  setMode: (mode: ThemeMode) => void;
  isDark: boolean;
} {
  const [mode, setModeState] = useState<ThemeMode>(
    () => getStoredThemeMode() ?? DEFAULT_THEME_MODE
  );
  const [systemDark, setSystemDark] = useState<boolean>(() => systemPrefersDark());

  // Reacciona a los cambios de la preferencia del sistema (modo 'system').
  useEffect(() => {
    if (typeof window === 'undefined' || typeof window.matchMedia !== 'function') {
      return;
    }
    let mediaQueryList: MediaQueryList;
    try {
      mediaQueryList = window.matchMedia(DARK_MEDIA_QUERY);
    } catch {
      return;
    }

    const handleChange = (event: MediaQueryListEvent | { matches?: boolean }) => {
      // `event.matches` es lo estándar; el fallback cubre jsdom antiguos.
      setSystemDark(typeof event.matches === 'boolean' ? event.matches : mediaQueryList.matches);
    };

    if (typeof mediaQueryList.addEventListener === 'function') {
      mediaQueryList.addEventListener('change', handleChange);
      return () => mediaQueryList.removeEventListener('change', handleChange);
    }
    // Safari < 14 / jsdom antiguos: API obsoleta addListener/removeListener.
    mediaQueryList.addListener(handleChange);
    return () => mediaQueryList.removeListener(handleChange);
  }, []);

  const isDark = mode === 'system' ? systemDark : mode === 'dark';

  // Refleja el tema efectivo en el DOM cada vez que cambia.
  useEffect(() => {
    applyThemeMode(mode);
  }, [mode, isDark]);

  const setMode = useCallback((next: ThemeMode) => {
    setModeState(next);
    storeThemeMode(next);
  }, []);

  return { mode, setMode, isDark };
}

export default useTheme;