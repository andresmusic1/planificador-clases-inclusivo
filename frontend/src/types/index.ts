// =============================================================================
// Tipos del frontend, alineados con el contrato real del backend (FastAPI,
// montado bajo /api/v1). Fuente de verdad: backend/app/models/*.py
// =============================================================================

// --- Enums (backend/app/models/enums.py) ---

export type UserRole = 'teacher' | 'admin';
export type UserStatus = 'active' | 'inactive' | 'suspended';

export type TipoEstudiante =
  | 'regular'
  | 'necesidades_especiales'
  | 'superdotado'
  | 'dificultades_aprendizaje'
  | 'discapacidad_visual'
  | 'discapacidad_auditiva'
  | 'discapacidad_motora'
  | 'discapacidad_cognitiva';

export type TipoPlantilla = 'general' | 'especifica' | 'adaptada' | 'proyecto' | 'evaluacion';

export type TipoMomento = 'inicio' | 'desarrollo' | 'cierre';

export type TipoActividad =
  | 'individual'
  | 'grupal'
  | 'plenaria'
  | 'practica'
  | 'teorica'
  | 'evaluativa'
  | 'ludica';

// Categorías inclusivas de perfiles de estudiantes (wizard, paso 2).
// Basadas en el Decreto 1421 de 2017 y el DUA.
export type CategoriaPerfil =
  | 'regular'
  | 'discapacidad'
  | 'aprendizaje_neurodivergencia'
  | 'talento_excepcional';

// Referentes curriculares colombianos (wizard, paso 1):
// EBC = Estándares Básicos de Competencia, DBA = Derechos de Aprendizaje.
export type TipoReferenteCurricular = 'ebc' | 'dba';

// Fases de la secuencia didáctica del MEN (sub-bloques dentro de los
// momentos de clase, wizard pasos 3-5):
// Exploración → Estructuración → Práctica → Transferencia → Valoración.
export type FaseMEN =
  | 'exploracion'
  | 'estructuracion'
  | 'practica'
  | 'transferencia'
  | 'valoracion';

// Formatos accesibles en los que puede estar disponible un recurso
// (wizard, paso 6), para garantizar el acceso a todos los estudiantes.
export type FormatoAccesible =
  | 'visual'
  | 'alto_contraste'
  | 'tactil'
  | 'auditivo'
  | 'subtitulado'
  | 'lectura_facil'
  | 'lengua_senas'
  | 'ampliado';

// Las 9 opciones DUA (3 por cada principio del DUA)
export type PrincipioDUA =
  // Principio 1: múltiples medios de representación
  | 'opciones_percepcion'
  | 'opciones_lenguaje'
  | 'opciones_comprension'
  // Principio 2: múltiples medios de acción y expresión
  | 'opciones_accion_fisica'
  | 'opciones_expresion'
  | 'opciones_funciones_ejecutivas'
  // Principio 3: múltiples formas de implicación
  | 'opciones_interes'
  | 'opciones_esfuerzo'
  | 'opciones_autorregulacion';

export type EstadoPlanificacion =
  | 'borrador'
  | 'en_revision'
  | 'aprobada'
  | 'archivada'
  | 'finalizado';

export type TipoRecurso =
  | 'material_fisico'
  | 'recurso_digital'
  | 'herramienta_tecnologica'
  | 'espacio_fisico'
  | 'recurso_humano';

export type TipoEvaluacion =
  | 'diagnostica'
  | 'formativa'
  | 'sumativa'
  | 'autoevaluacion'
  | 'coevaluacion'
  | 'heteroevaluacion';

// --- Usuario y autenticación (backend/app/models/user.py, core/auth.py) ---

export interface User {
  id: string;
  email: string;
  username: string;
  full_name: string;
  role: UserRole;
  status: UserStatus;
  institution?: string | null;
  subject_areas: string[];
  grade_levels: string[];
  last_login?: string | null;
  is_email_verified: boolean;
  fecha_creacion: string;
  fecha_modificacion: string;
}

// Respuesta de POST /auth/login y POST /auth/refresh (modelo Token, sin envoltorio)
export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

// Cuerpo de POST /auth/register (modelo UserCreate)
export interface RegisterPayload {
  email: string;
  username: string;
  full_name: string;
  password: string;
  role?: UserRole;
  institution?: string;
  subject_areas?: string[];
  grade_levels?: string[];
}

// --- Dominio de planificaciones (backend/app/models/lesson_plan.py y relacionados) ---

export interface PerfilEstudiante {
  tipo: TipoEstudiante;
  /** Categoría inclusiva del perfil (wizard, paso 2). El backend usa
   *  'regular' como valor por defecto; en el wizard se elige explícitamente. */
  categoria?: CategoriaPerfil;
  /** Barreras para el aprendizaje y la participación (wizard, paso 2). */
  barreras?: string[];
  /** Ajustes razonables asociados al perfil (término Decreto 1421). */
  ajustes_razonables?: string[];
  /** Aplica a la categoría discapacidad (PIAR, Decreto 1421). */
  tiene_piar?: boolean | null;
  necesidades_especiales: string[];
  adaptaciones_requeridas: string[];
  fortalezas: string[];
  desafios: string[];
  descripcion_adicional?: string | null;
}

// Referente curricular colombiano (EBC o DBA) — wizard, paso 1
export interface ReferenteCurricular {
  tipo_referente: TipoReferenteCurricular;
  area: string;
  grado: string;
  codigo?: string | null;
  descripcion: string;
}

// Catálogo estático MEN de referentes curriculares (EBC/DBA), servido por
// GET /api/v1/referentes: dato de referencia de solo lectura (Matemáticas,
// Lenguaje y Ciencias Naturales, 1° a 11°) que el wizard usa para
// preseleccionar referentes en lugar de transcribirlos manualmente.
export interface ReferenteCatalogo {
  tipo: TipoReferenteCurricular;
  area: string;
  grado: string;
  /** Ciclo de grados al que pertenece (ej. '1°-3°', '10°-11°'). */
  ciclo?: string | null;
  /** Pensamiento matemático, factor del lenguaje o disciplina/entorno. */
  componente?: string | null;
  /** Identificador corto del DBA dentro del grado (ej. 'DBA 3'); null en EBC. */
  codigo?: string | null;
  descripcion: string;
}

/** Opciones de filtro del catálogo (GET /api/v1/referentes/meta). */
export interface ReferentesMeta {
  areas: string[];
  /** Grados disponibles, en orden numérico (1° a 11°). */
  grados: string[];
  componentes_por_area: Record<string, string[]>;
}

/** Filtros opcionales y combinables del listado GET /api/v1/referentes/. */
export interface ReferentesQuery {
  tipo?: TipoReferenteCurricular;
  area?: string;
  grado?: string;
  componente?: string;
  search?: string;
}

export interface Adaptacion {
  descripcion: string;
  tipo_estudiante: string;
  recursos_adicionales: string[];
}

export interface Actividad {
  nombre: string;
  descripcion: string;
  duracion_minutos: number;
  tipo_actividad: TipoActividad;
  /** Fase de la secuencia didáctica MEN (sub-bloque del momento, wizard 3-5). */
  fase_men?: FaseMEN | null;
  principios_dua: PrincipioDUA[];
  adaptaciones: Adaptacion[];
  recursos: string[];
  instrucciones?: string | null;
  criterios_evaluacion: string[];
}

export interface MomentoClase {
  tipo: TipoMomento;
  duracion_minutos: number;
  actividades: Actividad[];
  principios_dua: PrincipioDUA[];
  recursos_necesarios: string[];
  objetivos_momento: string[];
  /** Ajustes específicos para este momento (opcional, wizard pasos 3-5). */
  ajustes_especificos?: string[];
  /** Retos de enriquecimiento para capacidades/talentos excepcionales. */
  retos_enriquecimiento?: string[];
}

export interface Recurso {
  nombre: string;
  tipo: TipoRecurso;
  descripcion?: string | null;
  cantidad?: number;
  disponible?: boolean;
  /** Formatos accesibles en los que está disponible el recurso (paso 6). */
  formatos_accesibles?: FormatoAccesible[];
}

export interface CriterioEvaluacion {
  descripcion: string;
  peso: number;
  indicadores: string[];
}

export interface Evaluacion {
  tipo: TipoEvaluacion;
  criterios: CriterioEvaluacion[];
  instrumentos: string[];
  adaptaciones_evaluacion: string[];
  /** Múltiples formas para que los estudiantes demuestren su aprendizaje (DUA). */
  formas_demostrar_aprendizaje?: string[];
}

export interface AdaptacionDUA {
  principio: PrincipioDUA;
  descripcion: string;
  estudiantes_objetivo: string[];
  recursos_adicionales: string[];
}

export interface CumplimientoNormativo {
  decreto_1421: boolean;
  estandares_basicos: boolean;
  dua_completo: boolean;
  observaciones: string[];
}

// Planificación completa — respuesta de GET /planificaciones/{id} (modelo Planificacion)
export interface Planificacion {
  id: string;
  titulo: string;
  area_conocimiento: string;
  grado: string;
  duracion_minutos: number;
  objetivo_general: string;
  objetivos_especificos: string[];
  /** Referentes curriculares EBC/DBA (wizard, paso 1). */
  referentes_curriculares?: ReferenteCurricular[];
  perfiles_estudiantes: PerfilEstudiante[];
  momento_inicio: MomentoClase | null;
  momento_desarrollo: MomentoClase | null;
  momento_cierre: MomentoClase | null;
  recursos: Recurso[];
  evaluacion: Evaluacion | null;
  adaptaciones_dua: AdaptacionDUA[];
  cumplimiento_normativo: CumplimientoNormativo | null;
  docente_id: string;
  estado: EstadoPlanificacion;
  fecha_creacion: string;
  fecha_modificacion: string;
}

// Respuesta de POST/PUT /planificaciones y elementos del listado
// (PlanificacionResponse: incluye los campos del wizard con valores por
// defecto, por lo que los campos nuevos son opcionales en el tipo).
export interface PlanificacionResumen {
  id: string;
  titulo: string;
  area_conocimiento: string;
  grado: string;
  duracion_minutos: number;
  objetivo_general: string;
  objetivos_especificos: string[];
  referentes_curriculares?: ReferenteCurricular[];
  perfiles_estudiantes?: PerfilEstudiante[];
  momento_inicio?: MomentoClase | null;
  momento_desarrollo?: MomentoClase | null;
  momento_cierre?: MomentoClase | null;
  recursos?: Recurso[];
  evaluacion?: Evaluacion | null;
  adaptaciones_dua?: AdaptacionDUA[];
  cumplimiento_normativo?: CumplimientoNormativo | null;
  docente_id: string;
  estado: EstadoPlanificacion;
  fecha_creacion: string;
  fecha_modificacion: string;
}

// Cuerpo de POST /planificaciones/ (modelo PlanificacionCreate): campos
// básicos obligatorios + payload opcional completo del wizard.
export interface PlanificacionCreatePayload {
  titulo: string;
  area_conocimiento: string;
  grado: string;
  duracion_minutos: number;
  objetivo_general: string;
  objetivos_especificos?: string[];
  referentes_curriculares?: ReferenteCurricular[];
  perfiles_estudiantes?: PerfilEstudiante[];
  momento_inicio?: MomentoClase | null;
  momento_desarrollo?: MomentoClase | null;
  momento_cierre?: MomentoClase | null;
  recursos?: Recurso[];
  evaluacion?: Evaluacion | null;
  adaptaciones_dua?: AdaptacionDUA[];
  cumplimiento_normativo?: CumplimientoNormativo | null;
}

// Cuerpo de PUT /planificaciones/{id} (modelo PlanificacionUpdate, todo opcional)
export interface PlanificacionUpdatePayload {
  titulo?: string;
  area_conocimiento?: string;
  grado?: string;
  duracion_minutos?: number;
  objetivo_general?: string;
  objetivos_especificos?: string[];
  estado?: EstadoPlanificacion;
  referentes_curriculares?: ReferenteCurricular[];
  perfiles_estudiantes?: PerfilEstudiante[];
  momento_inicio?: MomentoClase | null;
  momento_desarrollo?: MomentoClase | null;
  momento_cierre?: MomentoClase | null;
  recursos?: Recurso[];
  evaluacion?: Evaluacion | null;
  adaptaciones_dua?: AdaptacionDUA[];
  cumplimiento_normativo?: CumplimientoNormativo | null;
}

// Respuesta de GET /planificaciones/stats (modelo PlanificacionStats)
export interface PlanificacionStats {
  total: number;
  borrador: number;
  en_revision: number;
  aprobada: number;
  archivada: number;
  finalizado: number;
}

// Cuerpo de POST /validation/validate-payload (modelo PlanificacionPayload):
// planificación completa sin datos de persistencia (id, docente_id, estado,
// fechas). Es el motor del paso 7 del wizard: valida borradores no guardados.
export interface PlanificacionPayload {
  titulo: string;
  area_conocimiento: string;
  grado: string;
  duracion_minutos: number;
  objetivo_general: string;
  objetivos_especificos: string[];
  referentes_curriculares: ReferenteCurricular[];
  perfiles_estudiantes: PerfilEstudiante[];
  momento_inicio?: MomentoClase | null;
  momento_desarrollo?: MomentoClase | null;
  momento_cierre?: MomentoClase | null;
  recursos: Recurso[];
  evaluacion?: Evaluacion | null;
  adaptaciones_dua: AdaptacionDUA[];
  cumplimiento_normativo?: CumplimientoNormativo | null;
}

// Estado interno del wizard: los datos del plan en edición más la posición
// del flujo. Se persiste como borrador en localStorage (autoguardado).
export interface DatosWizard {
  titulo: string;
  area_conocimiento: string;
  grado: string;
  duracion_minutos: number;
  objetivo_general: string;
  objetivos_especificos: string[];
  referentes_curriculares: ReferenteCurricular[];
  perfiles_estudiantes: PerfilEstudiante[];
  momento_inicio: MomentoClase | null;
  momento_desarrollo: MomentoClase | null;
  momento_cierre: MomentoClase | null;
  recursos: Recurso[];
  evaluacion: Evaluacion | null;
  adaptaciones_dua: AdaptacionDUA[];
}

// --- Plantillas (backend/app/models/template.py, template_api_models.py) ---

// PlantillaResumen — listado y respuestas de creación/actualización
export interface PlantillaResumen {
  id: string;
  nombre: string;
  descripcion: string;
  area_conocimiento: string;
  grado: string;
  tipo: TipoPlantilla;
  etiquetas: string[];
  popularidad: number;
  creador_id?: string | null;
  es_oficial: boolean;
  fecha_creacion: string;
  fecha_modificacion: string;
}

// EstructuraPlantilla — estructura interna de una plantilla (todo diccionario
// abierto en el backend)
export interface EstructuraPlantilla {
  estructura_momentos: Record<string, unknown>;
  actividades_sugeridas: Record<string, unknown>[];
  recursos_sugeridos: Record<string, unknown>[];
  adaptaciones_sugeridas: Record<string, unknown>[];
  evaluacion_sugerida?: Record<string, unknown> | null;
}

// PlantillaDetalle — respuesta de GET /plantillas/{id} (PlantillaDetailResponse)
export interface PlantillaDetalle extends PlantillaResumen {
  estructura: EstructuraPlantilla;
  adaptaciones_predefinidas: Record<string, unknown>[];
}

// Cuerpo de POST /plantillas/ (modelo PlantillaCreate)
export interface PlantillaCreatePayload {
  nombre: string;
  descripcion: string;
  area_conocimiento: string;
  grado: string;
  tipo: TipoPlantilla;
  etiquetas?: string[];
  estructura?: Record<string, unknown> | null;
  adaptaciones_predefinidas?: Record<string, unknown>[] | null;
}

// Cuerpo de PUT /plantillas/{id} (modelo PlantillaUpdate, todo opcional)
export interface PlantillaUpdatePayload {
  nombre?: string;
  descripcion?: string;
  area_conocimiento?: string;
  grado?: string;
  tipo?: TipoPlantilla;
  etiquetas?: string[];
  estructura?: Record<string, unknown> | null;
  adaptaciones_predefinidas?: Record<string, unknown>[] | null;
}

// Cuerpo de POST /plantillas/from-planificacion/{planificacion_id}
// (modelo PlantillaFromPlanificacion)
export interface PlantillaFromPlanificacionPayload {
  nombre: string;
  descripcion: string;
  tipo: TipoPlantilla;
  etiquetas?: string[];
  incluir_adaptaciones?: boolean;
}

// --- Parámetros de consulta de listados ---

export interface PlanificacionesQuery {
  page?: number;
  size?: number;
  area_conocimiento?: string;
  grado?: string;
  estado?: EstadoPlanificacion;
  search?: string;
  sort_by?: string;
  sort_order?: -1 | 1;
}

export interface PlantillasQuery {
  page?: number;
  size?: number;
  area_conocimiento?: string;
  grado?: string;
  tipo?: TipoPlantilla;
  etiqueta?: string[];
  search?: string;
  solo_oficiales?: boolean;
  sort_by?: string;
  sort_order?: -1 | 1;
}

// --- Respuestas de API (backend/app/models/api_models.py) ---

// Paginación real del backend: { items, total, page, size, pages }
export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
  pages: number;
}

// --- IA (backend/app/models/ai_models.py) ---

export interface ChatMessage {
  role: 'user' | 'assistant' | 'system';
  content: string;
}

export interface ActivitySuggestionResponse {
  suggestions: Record<string, unknown>[];
  provider: string;
}

export interface AdaptationSuggestionResponse {
  adaptations: Record<string, unknown>[];
  provider: string;
}

export interface LessonPlanReviewResponse {
  review: Record<string, unknown>;
  provider: string;
}

export interface ChatResponse {
  response: string;
  provider: string;
}

// --- Validación / cumplimiento (backend/app/models/validation.py) ---

export type ComplianceLevel = 'compliant' | 'partially_compliant' | 'non_compliant';
export type ValidationSeverity = 'error' | 'warning' | 'info';

export interface ValidationIssue {
  code: string;
  message: string;
  severity: ValidationSeverity;
  field?: string | null;
  suggestion?: string | null;
  context: Record<string, unknown>;
}

export interface UDLValidationResult {
  compliance_level: ComplianceLevel;
  coverage_percentage: number;
  covered_principles: PrincipioDUA[];
  missing_principles: PrincipioDUA[];
  principle_distribution: Record<string, number>;
  issues: ValidationIssue[];
  recommendations: string[];
}

export interface Decree1421ValidationResult {
  compliance_level: ComplianceLevel;
  required_adaptations_present: boolean;
  student_profiles_adequate: boolean;
  evaluation_adaptations_present: boolean;
  accessibility_measures: boolean;
  issues: ValidationIssue[];
  recommendations: string[];
}

export interface EducationalStandardsValidationResult {
  compliance_level: ComplianceLevel;
  curriculum_alignment: boolean;
  learning_objectives_adequate: boolean;
  assessment_methods_appropriate: boolean;
  time_allocation_reasonable: boolean;
  issues: ValidationIssue[];
  recommendations: string[];
}

export interface ComplianceReport {
  planificacion_id: string;
  validation_timestamp: string;
  overall_compliance: ComplianceLevel;
  compliance_score: number;
  udl_validation: UDLValidationResult;
  decree_1421_validation: Decree1421ValidationResult;
  educational_standards_validation: EducationalStandardsValidationResult;
  total_issues: number;
  critical_issues: number;
  warnings: number;
  required_actions: string[];
  suggested_improvements: string[];
  visual_indicators: Record<string, unknown>;
}

// Respuesta de POST /validation/validate (modelo ValidationResponse)
export interface ValidationResponse {
  success: boolean;
  report?: ComplianceReport | null;
  error_message?: string | null;
  processing_time_ms: number;
}

// Cuerpo de POST /validation/validate (modelo ValidationRequest)
export interface ValidationRequestPayload {
  planificacion_id: string;
  validation_types?: string[];
  strict_mode?: boolean;
  include_suggestions?: boolean;
}

// Respuestas de los chequeos específicos (devuelven dict libre del backend;
// se tipa la forma conocida). Las claves snake_case son las reales del backend.
export interface UdlComplianceResponse {
  planificacion_id: string;
  udl_validation: UDLValidationResult;
  timestamp: string;
}

export interface Decree1421ComplianceResponse {
  planificacion_id: string;
  decree_1421_validation: Decree1421ValidationResult;
  timestamp: string;
}

export interface EducationalStandardsComplianceResponse {
  planificacion_id: string;
  educational_standards_validation: EducationalStandardsValidationResult;
  timestamp: string;
}

export interface VisualIndicatorsResponse {
  planificacion_id: string;
  visual_indicators: Record<string, unknown>;
  basic_indicators: Record<string, unknown>;
  overall_compliance: ComplianceLevel;
  compliance_score: number;
  timestamp: string;
}

// --- Tipos de formulario ---

export interface WizardStepProps {
  data: Partial<Planificacion>;
  onUpdate: (data: Partial<Planificacion>) => void;
  onNext: () => void;
  onPrevious: () => void;
  isValid: boolean;
}

export interface NavigationItem {
  label: string;
  path: string;
  icon?: string;
  roles?: UserRole[];
}
