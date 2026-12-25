import {
  actividadEsValida,
  actividadVacia,
  aPayload,
  datosIniciales,
  mensajePasoIncompleto,
  momentoEsCoherente,
  pasoEsCompleto,
  requisitosParaFinalizar,
  sumarDuracionesActividades,
} from '../wizardValidation';
import { Actividad, DatosWizard, MomentoClase, PerfilEstudiante } from '../../types';

// Tests unitarios de las utilidades de validación del wizard: replican las
// reglas del backend (MomentoClase ±5 min, Actividad 1-180 min y descripciones
// ≥10, Planificacion.validar_consistencia ±10 min al finalizar).

function actividadValida(overrides: Partial<Actividad> = {}): Actividad {
  return {
    ...actividadVacia(),
    nombre: 'Exploración con material concreto',
    descripcion: 'Los estudiantes manipulan fracciones concretas para explorar la unidad.',
    duracion_minutos: 15,
    ...overrides,
  };
}

function momentoValido(tipo: MomentoClase['tipo'], overrides: Partial<MomentoClase> = {}): MomentoClase {
  const actividades = overrides.actividades ?? [actividadValida()];
  return {
    tipo,
    duracion_minutos: overrides.duracion_minutos ?? sumarDuracionesActividades(actividades),
    actividades,
    principios_dua: [],
    recursos_necesarios: [],
    objetivos_momento: [],
    ...overrides,
  };
}

function perfilRegular(): PerfilEstudiante {
  return {
    tipo: 'regular',
    categoria: 'regular',
    necesidades_especiales: [],
    adaptaciones_requeridas: [],
    fortalezas: [],
    desafios: [],
  };
}

function datosCompletos(): DatosWizard {
  return {
    ...datosIniciales(),
    titulo: 'Fracciones con material concreto',
    area_conocimiento: 'Matemáticas',
    grado: '5°',
    duracion_minutos: 90,
    objetivo_general: 'Introducir las fracciones propias con material concreto y enfoque DUA.',
    objetivos_especificos: ['Identificar la unidad fraccionaria en una figura concrete'],
    perfiles_estudiantes: [perfilRegular()],
    momento_inicio: momentoValido('inicio', {
      duracion_minutos: 15,
      actividades: [actividadValida({ duracion_minutos: 15 })],
    }),
    momento_desarrollo: momentoValido('desarrollo', {
      duracion_minutos: 60,
      actividades: [actividadValida({ duracion_minutos: 60 })],
    }),
    momento_cierre: momentoValido('cierre', {
      duracion_minutos: 15,
      actividades: [actividadValida({ duracion_minutos: 15 })],
    }),
  };
}

describe('datosIniciales', () => {
  it('devuelve un borrador vacío con duración por defecto de 90 minutos', () => {
    const datos = datosIniciales();
    expect(datos.titulo).toBe('');
    expect(datos.duracion_minutos).toBe(90);
    expect(datos.momento_inicio).toBeNull();
    expect(datos.momento_desarrollo).toBeNull();
    expect(datos.momento_cierre).toBeNull();
    expect(datos.recursos).toEqual([]);
    expect(datos.evaluacion).toBeNull();
  });
});

describe('sumarDuracionesActividades', () => {
  it('suma las duraciones de todas las actividades', () => {
    const actividades = [
      actividadValida({ duracion_minutos: 15 }),
      actividadValida({ duracion_minutos: 25 }),
    ];
    expect(sumarDuracionesActividades(actividades)).toBe(40);
  });

  it('devuelve 0 para una lista vacía', () => {
    expect(sumarDuracionesActividades([])).toBe(0);
  });
});

describe('momentoEsCoherente', () => {
  it('un momento nulo o sin actividades nunca es coherente', () => {
    expect(momentoEsCoherente(null)).toBe(false);
    expect(momentoEsCoherente(momentoValido('inicio', { actividades: [] }))).toBe(false);
  });

  it('es coherente cuando la duración coincide con la suma de actividades', () => {
    expect(momentoEsCoherente(momentoValido('inicio'))).toBe(true);
  });

  it('acepta una diferencia de hasta 5 minutos (tolerancia del backend)', () => {
    const momento = momentoValido('inicio', { duracion_minutos: 18 });
    expect(momentoEsCoherente(momento)).toBe(true);
  });

  it('rechaza diferencias mayores a 5 minutos', () => {
    const momento = momentoValido('inicio', { duracion_minutos: 30 });
    expect(momentoEsCoherente(momento)).toBe(false);
  });
});

describe('actividadEsValida', () => {
  it('una actividad completa es válida', () => {
    expect(actividadEsValida(actividadValida())).toBe(true);
  });

  it('exige nombre con al menos 1 carácter (solo espacios no cuenta)', () => {
    expect(actividadEsValida(actividadValida({ nombre: '' }))).toBe(false);
    expect(actividadEsValida(actividadValida({ nombre: '   ' }))).toBe(false);
  });

  it('exige descripción de al menos 10 caracteres', () => {
    expect(actividadEsValida(actividadValida({ descripcion: 'Corta' }))).toBe(false);
    expect(actividadEsValida(actividadValida({ descripcion: '1234567890' }))).toBe(true);
  });

  it('la duración debe estar entre 1 y 180 minutos', () => {
    expect(actividadEsValida(actividadValida({ duracion_minutos: 0 }))).toBe(false);
    expect(actividadEsValida(actividadValida({ duracion_minutos: 181 }))).toBe(false);
    expect(actividadEsValida(actividadValida({ duracion_minutos: 1 }))).toBe(true);
    expect(actividadEsValida(actividadValida({ duracion_minutos: 180 }))).toBe(true);
  });
});

describe('pasoEsCompleto', () => {
  it('el paso 0 exige título, área, grado, objetivo general y duración mínimos', () => {
    expect(pasoEsCompleto(0, datosIniciales())).toBe(false);

    const completos = {
      ...datosIniciales(),
      titulo: 'Fracciones básicas',
      area_conocimiento: 'Matemáticas',
      grado: '5°',
      objetivo_general: 'Introducir las fracciones con enfoque DUA en el aula.',
      duracion_minutos: 90,
    };
    expect(pasoEsCompleto(0, completos)).toBe(true);

    expect(pasoEsCompleto(0, { ...completos, titulo: 'Cort' })).toBe(false);
    expect(pasoEsCompleto(0, { ...completos, duracion_minutos: 20 })).toBe(false);
  });

  it('el paso 1 exige al menos un perfil de estudiante', () => {
    expect(pasoEsCompleto(1, datosIniciales())).toBe(false);
    expect(pasoEsCompleto(1, { ...datosIniciales(), perfiles_estudiantes: [perfilRegular()] })).toBe(true);
  });

  it('los pasos 2-4 exigen un momento coherente con actividades válidas', () => {
    const vacio = datosIniciales();
    expect(pasoEsCompleto(2, vacio)).toBe(false);
    expect(pasoEsCompleto(3, vacio)).toBe(false);
    expect(pasoEsCompleto(4, vacio)).toBe(false);

    expect(pasoEsCompleto(2, { ...vacio, momento_inicio: momentoValido('inicio') })).toBe(true);

    // Actividad inviable (descripción <10): el paso no se completa aunque la
    // duración sea coherente — evita enviar un payload que el backend rechaza.
    const conActividadInvalida = {
      ...vacio,
      momento_inicio: momentoValido('inicio', {
        actividades: [actividadValida({ descripcion: 'Corta' })],
      }),
    };
    expect(pasoEsCompleto(2, conActividadInvalida)).toBe(false);

    // Duración incoherente con la suma de actividades.
    const conDuracionIncoherente = {
      ...vacio,
      momento_inicio: momentoValido('inicio', { duracion_minutos: 45 }),
    };
    expect(pasoEsCompleto(2, conDuracionIncoherente)).toBe(false);
  });

  it('el paso 5 se marca completo si hay recursos o evaluación', () => {
    const vacio = datosIniciales();
    expect(pasoEsCompleto(5, vacio)).toBe(false);
    expect(
      pasoEsCompleto(5, { ...vacio, recursos: [{ nombre: 'Fracciones concretas', tipo: 'material_fisico' }] })
    ).toBe(true);
    expect(
      pasoEsCompleto(5, {
        ...vacio,
        evaluacion: { tipo: 'formativa', criterios: [], instrumentos: [], adaptaciones_evaluacion: [] },
      })
    ).toBe(true);
  });
});

describe('mensajePasoIncompleto', () => {
  it('devuelve null cuando el paso está completo', () => {
    expect(mensajePasoIncompleto(0, datosCompletos())).toBeNull();
  });

  it('describe los mínimos faltantes del paso 0', () => {
    const mensaje = mensajePasoIncompleto(0, datosIniciales());
    expect(mensaje).toContain('título');
    expect(mensaje).toContain('objetivo general');
  });

  it('pide al menos un perfil en el paso 1', () => {
    expect(mensajePasoIncompleto(1, datosIniciales())).toContain('al menos un perfil');
  });

  it('pide actividades en los pasos 2-4', () => {
    expect(mensajePasoIncompleto(2, datosIniciales())).toContain('al menos una actividad');
  });

  it('avisa cuando hay actividades incompletas', () => {
    const datos = {
      ...datosIniciales(),
      momento_inicio: momentoValido('inicio', {
        actividades: [actividadValida({ nombre: '', descripcion: '' })],
      }),
    };
    expect(mensajePasoIncompleto(2, datos)).toContain('incompletas');
  });

  it('avisa cuando la duración no coincide con la suma de actividades', () => {
    const datos = {
      ...datosIniciales(),
      momento_inicio: momentoValido('inicio', { duracion_minutos: 45 }),
    };
    expect(mensajePasoIncompleto(2, datos)).toContain('debe coincidir');
  });
});

describe('requisitosParaFinalizar', () => {
  it('exige al menos un objetivo específico', () => {
    const requisitos = requisitosParaFinalizar(datosIniciales());
    expect(requisitos.length).toBeGreaterThan(0);
    expect(requisitos[0].cumple).toBe(false);
    expect(requisitos[0].mensaje).toContain('objetivo específico');
  });

  it('un plan completo cumple todos los requisitos', () => {
    const requisitos = requisitosParaFinalizar(datosCompletos());
    expect(requisitos.length).toBeGreaterThan(0);
    expect(requisitos.every((req) => req.cumple)).toBe(true);
  });

  it('falla si la duración total no coincide con la suma de momentos (±10 min)', () => {
    const datos = { ...datosCompletos(), duracion_minutos: 120 };
    const requisitos = requisitosParaFinalizar(datos);
    const requisitoDuracion = requisitos.find((req) => req.mensaje.includes('duración total'));
    expect(requisitoDuracion?.cumple).toBe(false);
  });

  it('falla si algún momento tiene actividades incompletas', () => {
    const datos = {
      ...datosCompletos(),
      momento_inicio: momentoValido('inicio', {
        actividades: [actividadValida({ descripcion: 'Muy corta' })],
      }),
    };
    const requisitos = requisitosParaFinalizar(datos);
    expect(requisitos.some((req) => !req.cumple)).toBe(true);
  });
});

describe('aPayload', () => {
  it('serializa los datos del wizard al cuerpo de la API', () => {
    const payload = aPayload(datosCompletos());
    expect(payload.titulo).toBe('Fracciones con material concreto');
    expect(payload.momento_inicio?.actividades).toHaveLength(1);
    expect(payload.perfiles_estudiantes).toHaveLength(1);
  });

  it('recorta espacios en los campos de texto', () => {
    const payload = aPayload({
      ...datosIniciales(),
      titulo: '  Fracciones  ',
      area_conocimiento: ' Matemáticas ',
      grado: ' 5° ',
      objetivo_general: '  Objetivo general lo suficientemente largo.  ',
    });
    expect(payload.titulo).toBe('Fracciones');
    expect(payload.area_conocimiento).toBe('Matemáticas');
    expect(payload.grado).toBe('5°');
    expect(payload.objetivo_general).toBe('Objetivo general lo suficientemente largo.');
  });

  it('descarta los criterios de evaluación sin descripción', () => {
    const payload = aPayload({
      ...datosIniciales(),
      evaluacion: {
        tipo: 'formativa',
        criterios: [
          { descripcion: '', peso: 0, indicadores: [] },
          { descripcion: '   ', peso: 0, indicadores: [] },
          { descripcion: 'Identifica la unidad fraccionaria', peso: 100, indicadores: [] },
        ],
        instrumentos: [],
        adaptaciones_evaluacion: [],
      },
    });
    expect(payload.evaluacion).not.toBeNull();
    expect(payload.evaluacion?.criterios).toHaveLength(1);
    expect(payload.evaluacion?.criterios[0].descripcion).toBe('Identifica la unidad fraccionaria');
  });

  it('mantiene la evaluación nula cuando no se registró', () => {
    expect(aPayload(datosIniciales()).evaluacion).toBeNull();
  });
});
