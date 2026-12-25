import {
  DEFAULT_THEME_MODE,
  THEME_STORAGE_KEY,
  applyThemeMode,
  getStoredThemeMode,
  initTheme,
  resolveThemeMode,
  storeThemeMode,
  systemPrefersDark,
} from '../theme';

// Lógica pura del tema (utils/theme.ts). jsdom (Jest 27 / CRA 5) no expone
// window.matchMedia, de modo que systemPrefersDark() es determinísticamente
// false y los modos 'system' resuelven a claro en las pruebas.

describe('theme utils', () => {
  beforeEach(() => {
    window.localStorage.clear();
    document.documentElement.classList.remove('dark');
  });

  afterEach(() => {
    window.localStorage.clear();
    document.documentElement.classList.remove('dark');
  });

  describe('getStoredThemeMode / storeThemeMode', () => {
    it('devuelve null cuando no hay preferencia guardada', () => {
      expect(getStoredThemeMode()).toBeNull();
    });

    it('persiste y recupera cada modo válido', () => {
      (['light', 'dark', 'system'] as const).forEach((mode) => {
        storeThemeMode(mode);
        expect(window.localStorage.getItem(THEME_STORAGE_KEY)).toBe(mode);
        expect(getStoredThemeMode()).toBe(mode);
      });
    });

    it('devuelve null si el valor guardado es inválido', () => {
      window.localStorage.setItem(THEME_STORAGE_KEY, 'sepia');
      expect(getStoredThemeMode()).toBeNull();
    });
  });

  describe('systemPrefersDark', () => {
    it('es false de forma determinista cuando matchMedia no existe (jsdom)', () => {
      expect(typeof window.matchMedia).not.toBe('function');
      expect(systemPrefersDark()).toBe(false);
    });
  });

  describe('resolveThemeMode', () => {
    it('mantiene los modos explícitos', () => {
      expect(resolveThemeMode('light')).toBe('light');
      expect(resolveThemeMode('dark')).toBe('dark');
    });

    it('resuelve "system" a claro cuando el sistema no lo prefiere oscuro', () => {
      expect(resolveThemeMode('system')).toBe('light');
    });
  });

  describe('applyThemeMode', () => {
    it('añade la clase dark en <html> para el modo oscuro', () => {
      applyThemeMode('dark');
      expect(document.documentElement.classList.contains('dark')).toBe(true);
    });

    it('retira la clase dark para el modo claro', () => {
      document.documentElement.classList.add('dark');
      applyThemeMode('light');
      expect(document.documentElement.classList.contains('dark')).toBe(false);
    });

    it('aplica el tema resuelto al inicializar sin preferencia guardada', () => {
      initTheme();
      // Sin preferencia guardada el modo por defecto es 'system', que en
      // jsdom resuelve a claro: la clase dark no debe estar presente.
      expect(getStoredThemeMode()).toBeNull();
      expect(DEFAULT_THEME_MODE).toBe('system');
      expect(document.documentElement.classList.contains('dark')).toBe(false);
    });

    it('restaura la preferencia guardada al inicializar', () => {
      storeThemeMode('dark');
      initTheme();
      expect(document.documentElement.classList.contains('dark')).toBe(true);
    });
  });
});
