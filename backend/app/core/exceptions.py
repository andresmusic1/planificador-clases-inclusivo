"""
Excepciones de aplicación centralizadas.

Los endpoints y dependencias elevan estas excepciones en lugar de
`HTTPException` sueltas; un único handler global (registrado en `main.py`)
las convierte en respuestas JSON consistentes: `{"detail": "<mensaje>"}`.

Nota: la excepción de validación de entrada se llama `AppValidationError`
(en lugar de `ValidationError`) para evitar colisión de nombres con
`pydantic.ValidationError`, que se importa con frecuencia en este proyecto.
"""
from fastapi import status


class AppException(Exception):
    """Clase base para errores esperados de la aplicación."""

    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR

    def __init__(self, detail: str, status_code: int | None = None) -> None:
        self.detail = detail
        if status_code is not None:
            self.status_code = status_code
        super().__init__(detail)


class UnauthorizedError(AppException):
    """401: credenciales inválidas, token ausente/expirado o cuenta inactiva."""

    status_code = status.HTTP_401_UNAUTHORIZED


class ForbiddenError(AppException):
    """403: el usuario autenticado no tiene permiso sobre el recurso."""

    status_code = status.HTTP_403_FORBIDDEN


class NotFoundError(AppException):
    """404: el recurso no existe."""

    status_code = status.HTTP_404_NOT_FOUND


class AppValidationError(AppException):
    """400: datos de entrada inválidos según reglas de negocio."""

    status_code = status.HTTP_400_BAD_REQUEST


class ConflictError(AppException):
    """409: conflicto con el estado actual del recurso."""

    status_code = status.HTTP_409_CONFLICT


class ServiceUnavailableError(AppException):
    """503: un servicio dependiente (p. ej. el proveedor de IA) no está disponible."""

    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
