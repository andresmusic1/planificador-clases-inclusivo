from fastapi import APIRouter
from app.api.v1.endpoints import auth, planificaciones, plantillas, ai, referentes
from app.api import validation

api_router = APIRouter()

# Include authentication routes
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])

# Include lesson plan routes
api_router.include_router(planificaciones.router, prefix="/planificaciones", tags=["lesson-plans"])

# Include template routes
api_router.include_router(plantillas.router, prefix="/plantillas", tags=["templates"])

# Include AI routes
api_router.include_router(ai.router, prefix="/ai", tags=["ai"])

# Include validation routes
api_router.include_router(validation.router, tags=["validation"])

# Include static MEN curricular reference catalog (EBC/DBA) — read-only, public
api_router.include_router(referentes.router, prefix="/referentes", tags=["referentes"])

# Health check endpoint
@api_router.get("/health")
async def api_health():
    return {"status": "API v1 healthy"}