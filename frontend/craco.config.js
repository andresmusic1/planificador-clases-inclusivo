// craco.config.js — Integración de Tailwind CSS v4 con CRA 5 (A5)
//
// ¿Por qué NO se usa la feature `style.postcss.plugins` de craco?
// ----------------------------------------------------------------
// craco 7.1.0 asigna `postcssOptions.plugins` como FUNCIÓN
// (() => [...pluginsCRA, ...pluginsUsuario]), pero postcss-loader 6.2.1
// (fijado por CRA 5) solo acepta funciones a nivel del `postcssOptions`
// completo, no dentro de `plugins`. Cuando encuentra una función ahí,
// ejecuta Object.entries(fn) -> [] y DESCARTA SILENCIOSAMENTE todos los
// plugins (incluidos los propios de CRA: flexbugs/preset-env/normalize).
// Verificado empíricamente: forma función -> 0 plugins resueltos;
// forma array -> 5 plugins resueltos.
//
// Solución: evitar la feature `style` e inyectar el plugin directamente
// vía `webpack.configure` (que craco ejecuta DESPUÉS de la feature style)
// usando la forma ARRAY que postcss-loader sí soporta. Se imita la
// integración nativa de Tailwind de CRA (react-scripts/config/webpack.config.js,
// variable useTailwind): plugin de Tailwind primero y sin postcss-normalize,
// ya que el preflight de Tailwind v4 lo reemplaza.

const path = require('path');
const tailwindPostcss = require('@tailwindcss/postcss');

// Plugins de la lista por defecto de CRA que se descartan:
// postcss-normalize es reemplazado por el preflight de Tailwind v4
// (igual que hace CRA en su integración nativa useTailwind).
const REMOVED_PLUGINS = new Set(['postcss-normalize']);

// Coincide con reglas de postcss-loader (mismo criterio que craco loaderByName)
function isPostcssLoaderRule(rule) {
  return (
    !!rule &&
    typeof rule === 'object' &&
    typeof rule.loader === 'string' &&
    /(^|[\\/])postcss-loader[\\/]/.test(rule.loader)
  );
}

// Nombre de un plugin de postcss en cualquiera de las formas admitidas
// por pluginFactory de postcss-loader: string, [nombre, opciones], objeto
function pluginName(plugin) {
  if (typeof plugin === 'string') return plugin;
  if (Array.isArray(plugin)) return plugin[0];
  if (plugin && typeof plugin === 'object') return Object.keys(plugin)[0];
  return null;
}

// Resuelve la lista actual de plugins de forma defensiva:
// CRA 5 entrega un array; si alguien reactiva la feature `style` de craco
// (o una versión futura entrega una función), se resuelve igualmente.
function resolveExistingPlugins(postcssOptions) {
  const raw = postcssOptions && postcssOptions.plugins;
  if (typeof raw === 'function') {
    try {
      const resolved = raw();
      return Array.isArray(resolved) ? resolved : [];
    } catch {
      return [];
    }
  }
  return Array.isArray(raw) ? raw : [];
}

// Recorre module.rules de forma recursiva (oneOf/use anidados) y reemplaza
// los plugins de cada postcss-loader por la forma array:
// [tailwindPostcss, ...pluginsCRA sin postcss-normalize]
function patchPostcssRules(rules, counter) {
  for (const rule of rules || []) {
    if (!rule || typeof rule === 'string') continue;

    if (isPostcssLoaderRule(rule) && rule.options && rule.options.postcssOptions) {
      const existing = resolveExistingPlugins(rule.options.postcssOptions);
      const kept = existing.filter((plugin) => {
        const name = pluginName(plugin);
        return !name || !REMOVED_PLUGINS.has(name);
      });
      // Forma ARRAY: la única que postcss-loader 6.2.1 procesa correctamente
      rule.options.postcssOptions.plugins = [tailwindPostcss, ...kept];
      counter.count += 1;
    }

    if (rule.use) {
      patchPostcssRules(Array.isArray(rule.use) ? rule.use : [rule.use], counter);
    }
    if (rule.oneOf) {
      patchPostcssRules(rule.oneOf, counter);
    }
  }
}

module.exports = {
  webpack: {
    configure(webpackConfig) {
      const counter = { count: 0 };
      patchPostcssRules(webpackConfig.module && webpackConfig.module.rules, counter);

      // Si la estructura de reglas cambia (p. ej. actualización de CRA),
      // fallar ruidosamente en vez de producir CSS sin procesar en silencio.
      if (counter.count === 0) {
        throw new Error(
          'craco.config.js: no se encontró ningún postcss-loader en module.rules. ' +
          'Revisa la estructura de reglas de webpack (CRA/react-scripts).'
        );
      }

      return webpackConfig;
    },
  },

  jest: {
    // A7 — Jest de CRA 5 (Jest 27) resuelve módulos con el algoritmo legacy
    // (`main`/`browser` de package.json) y NO entiende el mapa `exports`.
    //
    // react-router-dom v7 declara "main": "./dist/main.js", pero ese archivo
    // no existe (el paquete solo embarca dist/index.js + dist/index.mjs y un
    // mapa `exports`); por eso `require('react-router-dom')` falla en Jest con
    // "Cannot find module 'react-router-dom'" (webpack 5 sí lee `exports` y
    // por eso `start`/`build` funcionan).
    //
    // Además, dist/index.js de react-router-dom hace require("react-router/dom"),
    // una subruta que solo existe en el mapa `exports` (físicamente está en
    // react-router/dist/development/dom-export.js, CJS).
    //
    // Nota: `react-router` (paquete base) NO necesita mapper: su `main`
    // (./dist/development/index.js) sí existe y es CJS.
    //
    // craco fusiona `jest.configure` con la config de CRA mediante
    // merge profundo (lodash.mergeWith), por lo que los moduleNameMapper
    // por defecto de CRA (^react-native$, CSS modules) se conservan.
    configure: {
      moduleNameMapper: {
        '^react-router-dom$':
          '<rootDir>/node_modules/react-router-dom/dist/index.js',
        '^react-router/dom$':
          '<rootDir>/node_modules/react-router/dist/development/dom-export.js',
      },
    },
  },
};
