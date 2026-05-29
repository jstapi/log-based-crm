from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.router import api_v1_router
from app.config import settings
from app.core.exceptions import (
    AppException, RequestValidationError,
    app_exception_handler, validation_exception_handler, http_exception_handler
)
from app.core.logging import setup_logging
from app.core.rate_limit import limiter, SlowAPIMiddleware
from fastapi import HTTPException

@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Rate limiting middleware (must be added before other middlewares in some cases)
app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)

# Other middlewares (order matters)
from app.middleware.request_id import RequestIDMiddleware
from app.middleware.logging import LoggingMiddleware
app.add_middleware(RequestIDMiddleware)
app.add_middleware(LoggingMiddleware)

# Exception handlers
app.add_exception_handler(AppException, app_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)  # built-in HTTPException

# Routers
app.include_router(api_v1_router, prefix="/api/v1")