"""
Shadow Query: The Data Conspiracy - Main Application Entry Point.

This module initializes the FastAPI application with proper middleware,
exception handlers, and routes.
"""

import logging

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import game, query
from app.core.config import get_settings
from app.core.exceptions import ShadowQueryException
from app.core.logging_config import setup_logging
from app.db import close_pool, init_pool

# Initialize settings and logging
settings = get_settings()
setup_logging(level="INFO")
logger = logging.getLogger(__name__)

# Initialize FastAPI application
app = FastAPI(
    title=settings.app_name,
    version="2.0.0",
    description="Interactive SQL mystery: Shadow Query — The Data Conspiracy",
    docs_url="/docs",
    redoc_url="/redoc",
)


# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception handlers
@app.exception_handler(ShadowQueryException)
async def shadow_query_exception_handler(
    request: Request, exc: ShadowQueryException
) -> JSONResponse:
    """
    Handle custom Shadow Query exceptions.

    Args:
        request: The request that caused the exception
        exc: The Shadow Query exception

    Returns:
        JSONResponse with error details
    """
    logger.warning(
        f"Shadow Query exception: {exc.message} | path={request.url.path} | details={exc.details}"
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message, "extra": exc.details},
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Handle unexpected exceptions.

    Args:
        request: The request that caused the exception
        exc: The exception

    Returns:
        JSONResponse with generic error message
    """
    logger.error(
        f"Unexpected error: {str(exc)} | path={request.url.path}", exc_info=True
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An unexpected error occurred. Please try again."},
    )


# Middleware for logging requests
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """
    Log all HTTP requests.

    Args:
        request: The incoming request
        call_next: The next middleware or route handler

    Returns:
        The response from the next handler
    """
    response = await call_next(request)
    logger.info(f"{request.method} {request.url.path} -> {response.status_code}")
    return response


# Lifecycle events
@app.on_event("startup")
async def on_startup() -> None:
    """Initialize resources on application startup."""
    logger.info("Starting Shadow Query application...")
    init_pool()
    logger.info("Database connection pool initialized")


@app.on_event("shutdown")
async def on_shutdown() -> None:
    """Clean up resources on application shutdown."""
    logger.info("Shutting down Shadow Query application...")
    close_pool()
    logger.info("Database connection pool closed")


# Include routers
app.include_router(game.router)
app.include_router(query.router)


# Health check endpoint
@app.get("/health", tags=["health"])
def health_check():
    """
    Health check endpoint.

    Returns:
        Status message
    """
    return {"status": "healthy", "service": "shadow-query"}


# Root endpoint
@app.get("/", tags=["root"])
def root():
    """
    Root endpoint.

    Returns:
        Welcome message with documentation links
    """
    return {
        "message": "Shadow Query: The Data Conspiracy - API v2.0",
        "documentation": "/docs",
        "redoc": "/redoc",
    }
