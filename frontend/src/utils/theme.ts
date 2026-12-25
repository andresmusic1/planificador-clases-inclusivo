// =============================================================================
// Tema claro/oscuro del sistema.
//
// Lógica pura (sin React) para que pueda reutilizarse desde el hook useTheme,
// el script inline de public/index.html (anti-FOUC) y los tests. La clase
// `dark` se aplica sobre <html> (document.documentElement); Tailwind v4 la
// consume mediante la variante registrada en index.css:
//   @custom-variant dark (&:where(.dark, .dark *));
// =============================================================================

/** Modos disponibles del selector de apariencia. */
export type ThemeMode = 'light' | 'dark' | 'system';

/** Clave de localStorage donde se persiste la elección del docente. */
export const THEME_STORAGE_KEY = 'theme_mode';

/** Media query de preferencia del sistema operativo. */
export const DARK_MEDIA_QUERY = '(prefers-color-scheme: dark)';

/** Modo por defecto cuando no hay preferencia guardada: seguir al sistema. */
export const DEFAULT_THEME_MODE: ThemeMode = 'system';

const VALID_MODES: ThemeMode[] = ['light', 'dark', 'system'];

/**
 * Lee la preferencia guardada en localStorage. Devuelve null si no existe,
 * está corrupta o el storage no está disponible (SSR / tests sin jsdom).
 */
export function getStoredThemeMode(): ThemeMode | null {
  try {
    if (typeof window === 'undefined' || !window.localStorage) return null;
    const stored = window.localStorage.getItem(THEME_STORAGE_KEY);
    if (stored && VALID_MODES.includes(stored as ThemeMode)) {
      return stored as ThemeMode;
    }
    return null;
  } catch {
    return null;
  }
}

/** Persiste la preferencia. Silencioso si el storage no está disponible. */
export function storeThemeMode(mode: ThemeMode): void {
  try {
    if (typeof window === 'undefined' || !window.localStorage) return;
    window.localStorage.setItem(THEME_STORAGE_KEY, mode);
  } catch {
    /* storage no disponible (modo privado / tests): se ignora */
  }
}

/**
 * ¿El sistema operativo prefiere tema oscuro? jsdom (Jest 27 / CRA 5) no
 * expone matchMedia, por lo que se devuelve false de forma determinista.
 */
export function systemPrefersDark(): boolean {
  try {
    if (
      typeof window === 'undefined' ||
      typeof window.matchMedia !== 'function'
    ) {
      return false;
    }
    return window.matchMedia(DARK_MEDIA_QUERY).matches;
  } catch {
    return false;
  }
}

/** Resuelve un modo (que puede ser 'system') a claro u oscuro concreto. */
export function resolveThemeMode(mode: ThemeMode): 'light' | 'dark' {
  if (mode === 'system') {
    return systemPrefersDark() ? 'dark' : 'light';
  }
  return mode;
}

/** Aplica (o retira) la clase `dark` en <html> según el modo resuelto. */
export function applyThemeMode(mode: ThemeMode): void {
  if (typeof document === 'undefined') return;
  const isDark = resolveThemeMode(mode) === 'dark';
  document.documentElement.classList.toggle('dark', isDark);
}

/**
 * Inicializa el tema antes del primer render (se invoca a nivel de módulo en
 * index.tsx). Evita el parpadeo claro→oscuro al cargar la aplicación.
 */
export function initTheme(): void {
  applyThemeMode(getStoredThemeMode() ?? DEFAULT_THEME_MODE);
}