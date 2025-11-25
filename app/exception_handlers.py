"""
Exception Handlers Module

This module defines custom exception handlers for the FastAPI application.
It includes handlers for:
- NotFoundException: Handles 404 errors.
- AppException: Handles application-specific exceptions.
- RequestValidationError: Handles Pydantic validation errors.
- HTTPException: Handles standard HTTP exceptions.
- Unhandled Exceptions: Catches any other unexpected errors.

Each handler logs the error details to the database using the `log_error` service
and returns a standardized JSON response to the client.
"""
from fastapi import Request, status, HTTPException, Depends
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.db.database import SessionLocal, get_db
from app.services.error_logger import log_error
from error.exceptions import NotFoundException, AppException

# -----------------------
# Exception Handlers
# -----------------------

async def not_found_exception_handler(request: Request, exc: NotFoundException, db: Session = Depends(get_db)):
    """
    Handler for NotFoundException (404).
    Logs the error and returns a 404 JSON response.
    """
    log_error(db, "NotFoundException", exc.message, exc.log_message, str(request.url), request.method)
    return JSONResponse(status_code=exc.status_code, content={"message": exc.message})

async def app_exception_handler(request: Request, exc: AppException, db: Session = Depends(get_db)):
    """
    Handler for generic AppExceptions.
    Logs the error and returns a JSON response with the appropriate status code.
    """
    log_error(db, "AppException", exc.message, exc.log_message, str(request.url), request.method)
    return JSONResponse(status_code=exc.status_code, content={"message": exc.message})

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Handler for RequestValidationError (422).
    Triggered when Pydantic validation fails.
    """
    # Manually create a database session since dependency injection might not be available or preferred here
    db = SessionLocal()
    log_error(db, "ValidationError", "Invalid input. Please check your request.", str(exc), str(request.url), request.method)
    db.close()
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"message": "Invalid input. Please check your request."},
    )

async def http_exception_handler(request: Request, exc: HTTPException):
    """
    Handler for standard FastAPI HTTPExceptions.
    """
    # Manually create a database session
    db = SessionLocal()
    log_error(
        db,
        "HTTPException",
        exc.detail if isinstance(exc.detail, str) else "API Error",
        str(exc.detail),
        str(request.url),
        request.method
    )
    db.close()
    return JSONResponse(
        status_code=exc.status_code,
        content={"message": exc.detail if isinstance(exc.detail, str) else "API Error"},
    )

async def unhandled_exception_handler(request: Request, call_next):
    """
    Middleware-like handler for all unhandled exceptions.
    Catches any exception not handled by other handlers, logs it, and returns a 500 error.
    """
    try:
        return await call_next(request)
    except StarletteHTTPException:
        # Let Starlette handle its own HTTP exceptions (like 404 from router)
        raise
    except Exception as exc:
        # Manually create a database session for logging
        db = SessionLocal()
        log_error(db, "UnhandledException", "An unexpected error occurred", str(exc), str(request.url), request.method)
        db.close()
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"message": "An unexpected error occurred"},
        )
