from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


class DomainError(Exception):
    def __init__(self, code: str, message: str, status_code: int = 400, details: dict | None = None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details or {}


class NotFoundError(DomainError):
    def __init__(self, message: str = "Topilmadi", code: str = "NOT_FOUND"):
        super().__init__(code, message, 404)


class PermissionDeniedError(DomainError):
    def __init__(self, message: str = "Ruxsat yo'q", code: str = "PERMISSION_DENIED"):
        super().__init__(code, message, 403)


class ConflictError(DomainError):
    def __init__(self, message: str = "Holat ziddiyati", code: str = "CONFLICT", details: dict | None = None):
        super().__init__(code, message, 409, details)


class ValidationError(DomainError):
    def __init__(self, message: str, code: str = "VALIDATION_ERROR", details: dict | None = None):
        super().__init__(code, message, 422, details)


def error_payload(code: str, message: str, details: dict | None = None) -> dict:
    return {"error": {"code": code, "message": message, "details": details or {}}}


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(DomainError)
    async def domain_handler(_: Request, exc: DomainError):
        return JSONResponse(status_code=exc.status_code, content=error_payload(exc.code, exc.message, exc.details))

    @app.exception_handler(RequestValidationError)
    async def validation_handler(_: Request, exc: RequestValidationError):
        first = exc.errors()[0] if exc.errors() else {}
        loc = ".".join(str(p) for p in first.get("loc", []) if p != "body") or "so'rov"
        message = f"Noto'g'ri ma'lumot: {loc}"
        return JSONResponse(
            status_code=422,
            content=error_payload("VALIDATION_ERROR", message, {"fields": exc.errors()}),
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_handler(_: Request, exc: StarletteHTTPException):
        code = "NOT_FOUND" if exc.status_code == 404 else "HTTP_ERROR"
        return JSONResponse(status_code=exc.status_code, content=error_payload(code, str(exc.detail)))
