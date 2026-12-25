import React, { useState } from 'react';

// =============================================================================
// ListaEtiquetas: editor simple de listas de texto (barreras, ajustes
// razonables, retos de enriquecimiento, formas de demostrar el aprendizaje,
// instrumentos…). El docente escribe y pulsa Enter (o el botón) para añadir;
// cada etiqueta se elimina con su botón.
// =============================================================================

interface ListaEtiquetasProps {
  label: string;
  etiquetas: string[];
  onChange: (etiquetas: string[]) => void;
  placeholder?: string;
  ayuda?: string;
  idBase: string;
}

const ListaEtiquetas: React.FC<ListaEtiquetasProps> = ({
  label,
  etiquetas,
  onChange,
  placeholder = 'Escriba y pulse Enter para añadir…',
  ayuda,
  idBase,
}) => {
  const [valor, setValor] = useState('');

  const añadir = () => {
    const texto = valor.trim();
    if (!texto) return;
    if (!etiquetas.includes(texto)) {
      onChange([...etiquetas, texto]);
    }
    setValor('');
  };

  const eliminar = (indice: number) => {
    onChange(etiquetas.filter((_, i) => i !== indice));
  };

  return (
    <div>
      <label
        htmlFor={`${idBase}-input`}
        className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
      >
        {label}
      </label>
      {ayuda && <p className="text-xs text-gray-500 dark:text-gray-400 mb-2">{ayuda}</p>}
      <div className="flex space-x-2">
        <input
          id={`${idBase}-input`}
          type="text"
          value={valor}
          onChange={(event) => setValor(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === 'Enter') {
              event.preventDefault();
              añadir();
            }
          }}
          placeholder={placeholder}
          className="flex-1 px-3 py-2 border border-gray-300 dark:border-gray-600 dark:bg-gray-800 dark:text-gray-100 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
        />
        <button
          type="button"
          onClick={añadir}
          disabled={!valor.trim()}
          className="px-3 py-2 text-sm font-medium text-primary-700 dark:text-primary-300 bg-primary-50 dark:bg-primary-900/30 hover:bg-primary-100 dark:hover:bg-primary-900/50 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
        >
          Añadir
        </button>
      </div>
      {etiquetas.length > 0 && (
        <ul className="mt-2 flex flex-wrap gap-2" aria-label={label}>
          {etiquetas.map((etiqueta, indice) => (
            <li
              key={`${etiqueta}-${indice}`}
              className="inline-flex items-center pl-3 pr-1 py-1 bg-gray-100 dark:bg-gray-700 text-gray-800 dark:text-gray-200 text-sm rounded-full"
            >
              <span className="mr-1">{etiqueta}</span>
              <button
                type="button"
                onClick={() => eliminar(indice)}
                aria-label={`Eliminar ${etiqueta}`}
                className="w-5 h-5 flex items-center justify-center text-gray-400 dark:text-gray-500 hover:text-red-600 dark:hover:text-red-400 rounded-full transition-colors"
              >
                ×
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
};

export default ListaEtiquetas;