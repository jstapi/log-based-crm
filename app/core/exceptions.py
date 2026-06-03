from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi import HTTPException
from fastapi.encoders import jsonable_encoder

class AppException(Exception):
    """Base app exception with message and optional HTTP status."""
    def __init__(self, detail: str, status_code: int = 400):
        self.detail = detail
        self.status_code = status_code

# invite exceptions

class BadRequestException(AppException):
    def __init__(self, detail: str = "Bad request"):
        super().__init__(detail, status.HTTP_400_BAD_REQUEST)

# Auth exceptions
class InvalidCredentialsException(AppException):
    def __init__(self, detail: str = "Invalid email or password"):
        super().__init__(detail, status.HTTP_401_UNAUTHORIZED)

class AccountLockedException(AppException):
    def __init__(self, detail: str = "Account temporarily locked"):
        super().__init__(detail, status.HTTP_423_LOCKED)

class AccountInactiveException(AppException):
    def __init__(self, detail: str = "Account not verified"):
        super().__init__(detail, status.HTTP_403_FORBIDDEN)

class TokenReuseException(AppException):
    def __init__(self, detail: str = "Token reuse detected"):
        super().__init__(detail, status.HTTP_401_UNAUTHORIZED)

class InvalidTokenException(AppException):
    def __init__(self, detail: str = "Invalid or expired token"):
        super().__init__(detail, status.HTTP_401_UNAUTHORIZED)

class UserAlreadyExistsException(AppException):
    def __init__(self, detail: str = "User already exists"):
        super().__init__(detail, status.HTTP_409_CONFLICT)

class NotFoundException(AppException):
    def __init__(self, detail: str = "Resource not found"):
        super().__init__(detail, status.HTTP_404_NOT_FOUND)

class RateLimitException(AppException):
    def __init__(self, detail: str = "Too many requests"):
        super().__init__(detail, status.HTTP_429_TOO_MANY_REQUESTS)

class ForbiddenException(AppException):
    def __init__(self, detail: str = "Permission denied"):
        super().__init__(detail, status.HTTP_403_FORBIDDEN)

# ---------------------------------------------------------------
# FastAPI exception handlers (registered in main.py)
# ---------------------------------------------------------------
async def app_exception_handler(request: Request, exc: AppException):
    # Structured logging would go here: log exception details but not the response
    return JSONResponse(
        status_code=exc.status_code,
        content=jsonable_encoder({"detail": exc.detail}),
    )

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    # Format errors in a cleaner way, avoiding exposing internals
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=jsonable_encoder({"detail": "Validation error", "errors": exc.errors()}),
    )

async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=jsonable_encoder({"detail": exc.detail}),
    )