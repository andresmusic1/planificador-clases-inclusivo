// =============================================================================
// Cliente HTTP del frontend, alineado con el contrato real del backend
// (FastAPI, montado bajo /api/v1).
//
// Particularidades del backend (verificadas en el código):
// - Las respuestas son modelos "desnudos" (sin envoltorio { success, data }).
// - Los errores tienen forma { "detail": ... } (HTTPException y el handler
//   global de AppException en main.py).
// - La paginación es { items, total, page, size, pages }.
// - POST /auth/login recibe { username_or_email, password } y devuelve
//   { access_token, refresh_token, token_type } (sin objeto usuario).
// - POST /auth/register devuelve el usuario creado (201), NO tokens: tras
//   registrar hay que iniciar sesión por separado.
// - POST /auth/refresh requiere cuerpo { refresh_token }.
// - POST /auth/logout (no DELETE) y devuelve { message }.
// - DELETE /planificaciones/{id} y /plantillas/{id} devuelven 204 sin cuerpo.
// - Los chequeos de cumplimiento reciben planificacion_id como query param.
// =============================================================================

import {
  ActivitySuggestionResponse,
  AdaptationSuggestionResponse,
  ChatMessage,
  ChatResponse,
  ComplianceReport,
  Decree1421ComplianceResponse,
  EducationalStandardsComplianceResponse,
  LessonPlanReviewResponse,
  PaginatedResponse,
  Planificacion,
  PlanificacionCreatePayload,
  PlanificacionPayload,
  PlanificacionResumen,
  PlanificacionStats,
  PlanificacionUpdatePayload,
  PlanificacionesQuery,
  PlantillaCreatePayload,
  PlantillaDetalle,
  PlantillaFromPlanificacionPayload,
  PlantillaResumen,
  PlantillaUpdatePayload,
  PlantillasQuery,
  ReferenteCatalogo,
  ReferentesMeta,
  ReferentesQuery,
  RegisterPayload,
  TokenResponse,
  UdlComplianceResponse,
  User,
  ValidationRequestPayload,
  ValidationResponse,
  VisualIndicatorsResponse,
} from '../types';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

const ACCESS_TOKEN_KEY = 'auth_token';
const REFRESH_TOKEN_KEY = 'auth_refresh_token';

/** Error de API con el estado HTTP asociado (para que los consumidores puedan
 *  reaccionar, p. ej. 401 -> redirigir a login). */
export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

/** Convierte el cuerpo de error del backend ({ detail }) en un mensaje legible.
 *  En errores 422, detail es una lista de { loc, msg, type }. */
function extractErrorMessage(errorData: unknown, status: number): string {
  if (errorData && typeof errorData === 'object' && 'detail' in errorData) {
    const detail = (errorData as { detail: unknown }).detail;

    if (typeof detail === 'string' && detail.trim()) {
      return detail;
    }

    if (Array.isArray(detail) && detail.length > 0) {
      // 422 de FastAPI: [{"loc": ["body", "campo"], "msg": "...", "type": "..."}]
      const parts = detail.map((item) => {
        const entry = item as { loc?: unknown; msg?: unknown };
        const field = Array.isArray(entry?.loc)
          ? entry.loc.filter((segment) => segment !== 'body').join('.')
          : '';
        const msg = typeof entry?.msg === 'string' ? entry.msg : 'Datos inválidos';
        return field ? `${field}: ${msg}` : msg;
      });
      return parts.join('; ');
    }
  }

  return `Error HTTP ${status}`;
}

class ApiService {
  private baseURL: string;
  private accessToken: string | null;
  private refreshTokenValue: string | null;

  constructor(baseURL: string = API_BASE_URL) {
    this.baseURL = baseURL;
    this.accessToken = localStorage.getItem(ACCESS_TOKEN_KEY);
    this.refreshTokenValue = localStorage.getItem(REFRESH_TOKEN_KEY);
  }

  // --- Gestión de tokens ---

  setToken(token: string) {
    this.accessToken = token;
    localStorage.setItem(ACCESS_TOKEN_KEY, token);
  }

  setTokens(tokens: TokenResponse) {
    this.setToken(tokens.access_token);
    this.refreshTokenValue = tokens.refresh_token;
    localStorage.setItem(REFRESH_TOKEN_KEY, tokens.refresh_token);
  }

  clearToken() {
    this.accessToken = null;
    this.refreshTokenValue = null;
    localStorage.removeItem(ACCESS_TOKEN_KEY);
    localStorage.removeItem(REFRESH_TOKEN_KEY);
  }

  getAccessToken(): string | null {
    return this.accessToken;
  }

  getRefreshToken(): string | null {
    return this.refreshTokenValue;
  }

  isAuthenticated(): boolean {
    return this.accessToken !== null;
  }

  // --- Núcleo de peticiones ---

  /** Renueva el access token usando el refresh token. Lanza ApiError si falla. */
  private async refresh(): Promise<void> {
    if (!this.refreshTokenValue) {
      throw new ApiError('No hay refresh token disponible', 401);
    }

    const response = await fetch(`${this.baseURL}/auth/refresh`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh_token: this.refreshTokenValue }),
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      this.clearToken();
      throw new ApiError(
        extractErrorMessage(errorData, response.status),
        response.status
      );
    }

    const tokens = (await response.json()) as TokenResponse;
    this.setTokens(tokens);
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {},
    isRetry = false
  ): Promise<T> {
    const url = `${this.baseURL}${endpoint}`;

    const headers: Record<string, string> = {
      ...(options.headers as Record<string, string> | undefined),
    };
    // Solo establecer Content-Type cuando hay cuerpo; el resto lo pone fetch.
    if (options.body !== undefined && !('Content-Type' in headers)) {
      headers['Content-Type'] = 'application/json';
    }
    if (this.accessToken) {
      headers['Authorization'] = `Bearer ${this.accessToken}`;
    }

    const response = await fetch(url, { ...options, headers });

    // 401 fuera de /auth: intentar renovar el token una sola vez y reintentar.
    if (response.status === 401 && !isRetry && !endpoint.startsWith('/auth/')) {
      try {
        await this.refresh();
        return this.request<T>(endpoint, options, true);
      } catch {
        throw new ApiError('Sesión expirada. Inicie sesión de nuevo.', 401);
      }
    }

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new ApiError(extractErrorMessage(errorData, response.status), response.status);
    }

    // 204 No Content y cuerpos vacíos: nada que deserializar.
    const text = await response.text();
    if (!text) {
      return undefined as T;
    }

    return JSON.parse(text) as T;
  }

  private buildQuery(params?: object): string {
    if (!params) {
      return '';
    }

    const queryParams = new URLSearchParams();
    Object.entries(params).forEach(([key, value]) => {
      if (value === undefined || value === null) {
        return;
      }
      if (Array.isArray(value)) {
        value.forEach((item) => queryParams.append(key, String(item)));
      } else {
        queryParams.append(key, String(value));
      }
    });

    const queryString = queryParams.toString();
    return queryString ? `?${queryString}` : '';
  }

  // --- Autenticación (backend/app/api/v1/endpoints/auth.py) ---

  /** POST /auth/login — recibe usuario o correo electrónico. */
  async login(usernameOrEmail: string, password: string): Promise<TokenResponse> {
    return this.request<TokenResponse>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ username_or_email: usernameOrEmail, password }),
    });
  }

  /** POST /auth/register — crea el usuario (201). NO devuelve tokens: tras
   *  registrar hay que llamar a login() para obtenerlos. */
  async register(payload: RegisterPayload): Promise<User> {
    return this.request<User>('/auth/register', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  }

  /** POST /auth/refresh — requiere el refresh token en el cuerpo. */
  async refreshToken(refreshToken: string): Promise<TokenResponse> {
    return this.request<TokenResponse>('/auth/refresh', {
      method: 'POST',
      body: JSON.stringify({ refresh_token: refreshToken }),
    });
  }

  /** GET /auth/me — usuario autenticado actual. */
  async getCurrentUser(): Promise<User> {
    return this.request<User>('/auth/me');
  }

  /** POST /auth/logout — el servidor no mantiene estado; el cliente descarta
   *  los tokens (clearToken lo hace useAuth en onSuccess). */
  async logout(): Promise<{ message: string }> {
    return this.request<{ message: string }>('/auth/logout', {
      method: 'POST',
    });
  }

  // --- Planificaciones (backend/app/api/v1/endpoints/planificaciones.py) ---

  /** GET /planificaciones/ — listado paginado con filtros y búsqueda. */
  async getPlanificaciones(
    params?: PlanificacionesQuery
  ): Promise<PaginatedResponse<PlanificacionResumen>> {
    return this.request<PaginatedResponse<PlanificacionResumen>>(
      `/planificaciones/${this.buildQuery(params)}`
    );
  }

  /** GET /planificaciones/stats — conteos por estado. */
  async getPlanificacionStats(): Promise<PlanificacionStats> {
    return this.request<PlanificacionStats>('/planificaciones/stats');
  }

  /** GET /planificaciones/{id} — planificación completa (snake_case). */
  async getPlanificacion(id: string): Promise<Planificacion> {
    return this.request<Planificacion>(`/planificaciones/${id}`);
  }

  /** POST /planificaciones/ — crea (201) y devuelve el resumen. */
  async createPlanificacion(payload: PlanificacionCreatePayload): Promise<PlanificacionResumen> {
    return this.request<PlanificacionResumen>('/planificaciones/', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  }

  /** PUT /planificaciones/{id} — actualización parcial; devuelve el resumen. */
  async updatePlanificacion(
    id: string,
    payload: PlanificacionUpdatePayload
  ): Promise<PlanificacionResumen> {
    return this.request<PlanificacionResumen>(`/planificaciones/${id}`, {
      method: 'PUT',
      body: JSON.stringify(payload),
    });
  }

  /** DELETE /planificaciones/{id} — 204 sin cuerpo. */
  async deletePlanificacion(id: string): Promise<void> {
    return this.request<void>(`/planificaciones/${id}`, {
      method: 'DELETE',
    });
  }

  /** POST /planificaciones/{id}/duplicate — el cuerpo es obligatorio
   *  (PlanificacionDuplicate); nuevo_titulo es opcional. */
  async duplicatePlanificacion(
    id: string,
    nuevoTitulo?: string
  ): Promise<PlanificacionResumen> {
    return this.request<PlanificacionResumen>(`/planificaciones/${id}/duplicate`, {
      method: 'POST',
      body: JSON.stringify({ nuevo_titulo: nuevoTitulo }),
    });
  }

  // --- Plantillas (backend/app/api/v1/endpoints/plantillas.py) ---

  /** GET /plantillas/ — listado paginado con filtros y búsqueda. */
  async getPlantillas(params?: PlantillasQuery): Promise<PaginatedResponse<PlantillaResumen>> {
    return this.request<PaginatedResponse<PlantillaResumen>>(
      `/plantillas/${this.buildQuery(params)}`
    );
  }

  /** GET /plantillas/{id} — plantilla completa con estructura. */
  async getPlantilla(id: string): Promise<PlantillaDetalle> {
    return this.request<PlantillaDetalle>(`/plantillas/${id}`);
  }

  /** POST /plantillas/ — crea (201) y devuelve el resumen. */
  async createPlantilla(payload: PlantillaCreatePayload): Promise<PlantillaResumen> {
    return this.request<PlantillaResumen>('/plantillas/', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  }

  /** PUT /plantillas/{id} — actualización parcial; devuelve el resumen. */
  async updatePlantilla(
    id: string,
    payload: PlantillaUpdatePayload
  ): Promise<PlantillaResumen> {
    return this.request<PlantillaResumen>(`/plantillas/${id}`, {
      method: 'PUT',
      body: JSON.stringify(payload),
    });
  }

  /** DELETE /plantillas/{id} — 204 sin cuerpo. */
  async deletePlantilla(id: string): Promise<void> {
    return this.request<void>(`/plantillas/${id}`, {
      method: 'DELETE',
    });
  }

  /** POST /plantillas/from-planificacion/{planificacion_id} */
  async createPlantillaFromPlanificacion(
    planificacionId: string,
    payload: PlantillaFromPlanificacionPayload
  ): Promise<PlantillaResumen> {
    return this.request<PlantillaResumen>(
      `/plantillas/from-planificacion/${planificacionId}`,
      {
        method: 'POST',
        body: JSON.stringify(payload),
      }
    );
  }

  // --- Catálogo MEN de referentes curriculares
  // (backend/app/api/v1/endpoints/referentes.py) ---

  /** GET /referentes/ — catálogo estático EBC/DBA con filtros opcionales
   *  (tipo/area/grado/componente/search). Sin paginación ni autenticación. */
  async getReferentes(params?: ReferentesQuery): Promise<ReferenteCatalogo[]> {
    return this.request<ReferenteCatalogo[]>(`/referentes/${this.buildQuery(params)}`);
  }

  /** GET /referentes/meta — opciones de filtro del catálogo (áreas, grados y
   *  componentes por área), para construir los selectores del picker. */
  async getReferentesMeta(): Promise<ReferentesMeta> {
    return this.request<ReferentesMeta>('/referentes/meta');
  }

  // --- IA (backend/app/api/v1/endpoints/ai.py) ---

  /** POST /ai/suggest-activities — cuerpo { context, provider }. */
  async suggestActivities(
    context: Record<string, unknown>,
    provider = 'openai'
  ): Promise<ActivitySuggestionResponse> {
    return this.request<ActivitySuggestionResponse>('/ai/suggest-activities', {
      method: 'POST',
      body: JSON.stringify({ context, provider }),
    });
  }

  /** POST /ai/suggest-adaptations — cuerpo { context, provider }. */
  async suggestAdaptations(
    context: Record<string, unknown>,
    provider = 'openai'
  ): Promise<AdaptationSuggestionResponse> {
    return this.request<AdaptationSuggestionResponse>('/ai/suggest-adaptations', {
      method: 'POST',
      body: JSON.stringify({ context, provider }),
    });
  }

  /** POST /ai/review-plan — cuerpo { lesson_plan, provider }. */
  async reviewPlan(
    lessonPlan: Record<string, unknown>,
    provider = 'openai'
  ): Promise<LessonPlanReviewResponse> {
    return this.request<LessonPlanReviewResponse>('/ai/review-plan', {
      method: 'POST',
      body: JSON.stringify({ lesson_plan: lessonPlan, provider }),
    });
  }

  /** POST /ai/chat — cuerpo { messages, context?, provider }. */
  async chat(
    messages: ChatMessage[],
    context?: Record<string, unknown>,
    provider = 'openai'
  ): Promise<ChatResponse> {
    return this.request<ChatResponse>('/ai/chat', {
      method: 'POST',
      body: JSON.stringify({ messages, context, provider }),
    });
  }

  // --- Validación / cumplimiento (backend/app/api/validation.py,
  //     montada en /api/v1/validation) ---

  /** POST /validation/validate — valida una planificación existente
   *  (por planificacion_id, no por cuerpo completo). */
  async validatePlanificacion(
    payload: ValidationRequestPayload
  ): Promise<ValidationResponse> {
    return this.request<ValidationResponse>('/validation/validate', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  }

  /** POST /validation/validate-payload — valida una planificación NO
   *  guardada (borrador del wizard): recibe el JSON completo del plan.
   *  El backend lo construye en memoria con estado=borrador, por lo que
   *  admite borradores parciales. Es el motor del paso 7 del wizard. */
  async validatePlanificacionPayload(
    payload: PlanificacionPayload
  ): Promise<ValidationResponse> {
    return this.request<ValidationResponse>('/validation/validate-payload', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  }

  /** GET /validation/report/{planificacion_id} */
  async getComplianceReport(planificacionId: string): Promise<ComplianceReport> {
    return this.request<ComplianceReport>(`/validation/report/${planificacionId}`);
  }

  /** POST /validation/udl-compliance — planificacion_id va como query param. */
  async checkUDLCompliance(planificacionId: string): Promise<UdlComplianceResponse> {
    return this.request<UdlComplianceResponse>(
      `/validation/udl-compliance${this.buildQuery({ planificacion_id: planificacionId })}`,
      { method: 'POST' }
    );
  }

  /** POST /validation/decree-1421-compliance — query param. */
  async checkDecree1421Compliance(
    planificacionId: string
  ): Promise<Decree1421ComplianceResponse> {
    return this.request<Decree1421ComplianceResponse>(
      `/validation/decree-1421-compliance${this.buildQuery({ planificacion_id: planificacionId })}`,
      { method: 'POST' }
    );
  }

  /** POST /validation/educational-standards-compliance — query param. */
  async checkEducationalStandardsCompliance(
    planificacionId: string
  ): Promise<EducationalStandardsComplianceResponse> {
    return this.request<EducationalStandardsComplianceResponse>(
      `/validation/educational-standards-compliance${this.buildQuery({
        planificacion_id: planificacionId,
      })}`,
      { method: 'POST' }
    );
  }

  /** GET /validation/visual-indicators/{planificacion_id} */
  async getVisualIndicators(planificacionId: string): Promise<VisualIndicatorsResponse> {
    return this.request<VisualIndicatorsResponse>(
      `/validation/visual-indicators/${planificacionId}`
    );
  }
}

export const apiService = new ApiService();
export default apiService;
