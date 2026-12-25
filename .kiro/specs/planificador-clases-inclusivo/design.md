# Design Document - Inclusive Class Planner

## Overview

The Inclusive Class Planner is a full-stack web application built with a modern architecture that separates concerns between a React frontend and FastAPI backend, with MongoDB as the primary data store. The system is designed to be scalable, maintainable, and accessible, with a focus on providing an intuitive user experience for Colombian teachers creating inclusive lesson plans.

## Architecture

### High-Level Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        A[React SPA]
        B[React Router]
        C[State Management]
        D[UI Components]
    end
    
    subgraph "API Layer"
        E[FastAPI Backend]
        F[Pydantic Models]
        G[Authentication]
        H[AI Integration]
    end
    
    subgraph "Data Layer"
        I[MongoDB]
        J[File Storage]
    end
    
    subgraph "External Services"
        K[AI Services]
        L[PDF Generation]
    end
    
    A --> E
    E --> I
    E --> K
    E --> L
    F --> I
    H --> K
```

### Technology Stack

**Frontend:**
- React 18+ with TypeScript
- React Router for navigation
- Tailwind CSS for styling
- React Hook Form for form management
- React Query for API state management

**Backend:**
- FastAPI with Python 3.9+
- Pydantic for data validation
- Motor (async MongoDB driver)
- JWT for authentication
- OpenAI/Anthropic API integration

**Database:**
- MongoDB for document storage
- GridFS for file attachments

## Components and Interfaces

### Frontend Components

#### Core Layout Components
- `AppLayout`: Main application shell with navigation
- `Sidebar`: Navigation menu with role-based access
- `Header`: User information and global actions
- `Breadcrumbs`: Navigation context

#### Wizard Components
- `PlanningWizard`: Main wizard container with step management
- `WizardStep`: Base component for individual steps
- `StepNavigation`: Forward/backward navigation with validation
- `ProgressIndicator`: Visual progress tracking

#### Specialized Step Components
- `BasicInfoStep`: General lesson plan information
- `StudentProfilesStep`: Student needs and characteristics
- `MomentoInicioStep`: Opening activities planning
- `MomentoDesarrolloStep`: Development activities planning
- `MomentoCierreStep`: Closing activities planning
- `RecursosEvaluacionStep`: Resources and evaluation criteria
- `RevisionFinalStep`: Final review and compliance check

#### Template Management
- `TemplateLibrary`: Browse and search templates
- `TemplateCard`: Individual template preview
- `TemplateModal`: Detailed template view
- `TemplateFilters`: Search and filtering interface

#### AI Assistant
- `AIAssistant`: Sidebar chat interface
- `SuggestionCard`: Individual AI suggestions
- `ContextualHelp`: Inline help and suggestions

### Backend API Structure

#### Authentication Endpoints
```
POST /api/auth/login
POST /api/auth/register
POST /api/auth/refresh
DELETE /api/auth/logout
```

#### Lesson Plan Management
```
GET /api/planificaciones/
POST /api/planificaciones/
GET /api/planificaciones/{id}
PUT /api/planificaciones/{id}
DELETE /api/planificaciones/{id}
POST /api/planificaciones/{id}/duplicate
```

#### Template Management
```
GET /api/plantillas/
GET /api/plantillas/by-area/{area}
GET /api/plantillas/by-grado/{grado}
POST /api/plantillas/
PUT /api/plantillas/{id}
```

#### AI Integration
```
POST /api/ai/suggest-activities
POST /api/ai/suggest-adaptations
POST /api/ai/review-plan
POST /api/ai/chat
```

#### Compliance and Validation
```
POST /api/validation/dua-compliance
POST /api/validation/normative-compliance
GET /api/validation/report/{plan_id}
```

## Data Models

### Core Data Models

#### Planificacion (Lesson Plan)
```python
class Planificacion(BaseModel):
    id: Optional[str] = None
    titulo: str
    area_conocimiento: str
    grado: str
    duracion_minutos: int
    objetivo_general: str
    objetivos_especificos: List[str]
    perfiles_estudiantes: List[PerfilEstudiante]
    momento_inicio: MomentoClase
    momento_desarrollo: MomentoClase
    momento_cierre: MomentoClase
    recursos: List[Recurso]
    evaluacion: Evaluacion
    adaptaciones_dua: List[AdaptacionDUA]
    cumplimiento_normativo: CumplimientoNormativo
    docente_id: str
    fecha_creacion: datetime
    fecha_modificacion: datetime
    estado: EstadoPlanificacion
```

#### PerfilEstudiante (Student Profile)
```python
class PerfilEstudiante(BaseModel):
    tipo: TipoEstudiante
    necesidades_especiales: List[str]
    adaptaciones_requeridas: List[str]
    fortalezas: List[str]
    desafios: List[str]
```

#### MomentoClase (Class Moment)
```python
class MomentoClase(BaseModel):
    tipo: TipoMomento  # inicio, desarrollo, cierre
    duracion_minutos: int
    actividades: List[Actividad]
    principios_dua: List[PrincipioDUA]
    recursos_necesarios: List[str]
```

#### Actividad (Activity)
```python
class Actividad(BaseModel):
    nombre: str
    descripcion: str
    duracion_minutos: int
    tipo_actividad: TipoActividad
    principios_dua: List[PrincipioDUA]
    adaptaciones: List[Adaptacion]
    recursos: List[str]
```

### Template and AI Models

#### Plantilla (Template)
```python
class Plantilla(BaseModel):
    id: Optional[str] = None
    nombre: str
    descripcion: str
    area_conocimiento: str
    grado: str
    etiquetas: List[str]
    estructura: EstructuraPlantilla
    adaptaciones_predefinidas: List[AdaptacionDUA]
    popularidad: int
    fecha_creacion: datetime
```

#### SugerenciaIA (AI Suggestion)
```python
class SugerenciaIA(BaseModel):
    tipo: TipoSugerencia
    contenido: str
    contexto: Dict[str, Any]
    confianza: float
    aplicada: bool = False
    feedback: Optional[str] = None
```

## Error Handling

### Frontend Error Handling
- Global error boundary for React component errors
- API error interceptors with user-friendly messages
- Form validation with real-time feedback
- Offline state detection and graceful degradation
- Retry mechanisms for failed API calls

### Backend Error Handling
- Custom exception classes for different error types
- Structured error responses with error codes
- Logging integration for debugging and monitoring
- Validation error details for form feedback
- Rate limiting and abuse prevention

### Error Response Format
```python
class ErrorResponse(BaseModel):
    error_code: str
    message: str
    details: Optional[Dict[str, Any]] = None
    timestamp: datetime
    request_id: str
```

## Testing Strategy

### Frontend Testing
- **Unit Tests**: Jest and React Testing Library for components
- **Integration Tests**: Testing component interactions and API calls
- **E2E Tests**: Playwright for critical user journeys
- **Accessibility Tests**: Automated a11y testing with axe-core
- **Visual Regression Tests**: Screenshot comparison for UI consistency

### Backend Testing
- **Unit Tests**: pytest for individual functions and classes
- **Integration Tests**: API endpoint testing with test database
- **Contract Tests**: API schema validation
- **Performance Tests**: Load testing for critical endpoints
- **Security Tests**: Authentication and authorization testing

### Test Coverage Goals
- Frontend: 80% code coverage minimum
- Backend: 90% code coverage minimum
- Critical paths: 100% coverage required
- Accessibility: WCAG 2.1 AA compliance verification

### Testing Data Management
- Automated test data generation with factories
- Database seeding for consistent test environments
- Mock services for external API dependencies
- Test isolation with database transactions

## Security Considerations

### Authentication and Authorization
- JWT-based authentication with refresh tokens
- Role-based access control (teacher, admin)
- Session management with secure token storage
- Password security with bcrypt hashing

### Data Protection
- Input validation and sanitization
- SQL injection prevention (NoSQL injection for MongoDB)
- XSS protection with content security policies
- CSRF protection for state-changing operations

### API Security
- Rate limiting to prevent abuse
- CORS configuration for cross-origin requests
- API versioning for backward compatibility
- Request/response logging for audit trails

## Performance Optimization

### Frontend Performance
- Code splitting and lazy loading for routes
- Component memoization for expensive renders
- Virtual scrolling for large lists
- Image optimization and lazy loading
- Service worker for caching strategies

### Backend Performance
- Database indexing for common queries
- Connection pooling for database connections
- Caching strategies for frequently accessed data
- Async/await patterns for I/O operations
- Background tasks for heavy processing

### Monitoring and Analytics
- Performance monitoring with metrics collection
- Error tracking and alerting
- User analytics for feature usage
- Database performance monitoring
- API response time tracking