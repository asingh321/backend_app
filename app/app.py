"""
Main Application Module

This module initializes the FastAPI application, configures middleware,
sets up exception handlers, and manages database connections and startup events.
"""
from fastapi import FastAPI
from sqlalchemy_utils import database_exists, create_database
from sqlalchemy import text  # Import text for raw SQL
from fastapi import HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.jobs.scheduler import start_scheduler
from fastapi.exceptions import RequestValidationError
from starlette.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles

from error.exceptions import NotFoundException, AppException
from app.db.database import engine, Base, SessionLocal
from app.routers.router import api_router
from app.exception_handlers import (
    not_found_exception_handler,
    app_exception_handler,
    validation_exception_handler,
    http_exception_handler,
    unhandled_exception_handler
)
import stripe
from app.config.config import STRIPE_SECRET_KEY

stripe.api_key = STRIPE_SECRET_KEY

def create_app() -> FastAPI:
    """
    Factory function to create and configure the FastAPI application.

    Returns:
        FastAPI: The configured FastAPI application instance.
    """
    app = FastAPI(
        title="Wellness Project",
        description="""
    A comprehensive Wellness Platform API that provides:

    - **User Management**: Registration, authentication, and profile management  
    - **Memberships & Subscriptions**: Flexible plans with monthly and yearly billing cycles  
    - **Services & Scheduling**: Manage wellness services (yoga, massage, cryotherapy, etc.) with customizable durations and buffers  
    - **Bookings & Payments**: Slot-based bookings with membership pricing, cancellations, payment integration and booking notifications  
    - **Multi-location Support**: Each location with independent services, timings, and availability  
    - **Discounts & Packages**: Support for special offers and bundled pricing  

    This API is built with **FastAPI** and designed for seamless integration with a modern frontend (e.g., Angular, Flutter).

    - **To enable push notification, need firebase-adminsdk-key.json from Firebase (from Client end).
    """,
        version="1.0.0",
        docs_url="/wellness_api/docs",
    )

    # -----------------------
    # Register Exception Handlers
    # -----------------------
    # Register custom handlers for specific exceptions
    app.add_exception_handler(NotFoundException, not_found_exception_handler)
    app.add_exception_handler(AppException, app_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(HTTPException, http_exception_handler)
    
    # Register global middleware for unhandled exceptions
    app.middleware("http")(unhandled_exception_handler)

    # Middleware for CORS (Cross-Origin Resource Sharing)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Or ["http://localhost:8000"] or your Flutter Web origin
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


    # Create database tables on startup if they don't exist
    @app.on_event("startup")
    def on_startup():
        """
        Startup event handler to initialize the database.
        Checks if the database exists, creates it if not, and creates tables.
        """
        # print("Application startup...")
        if not database_exists(engine.url):
            # print("Database does not exist, creating database...")
            create_database(engine.url)
        # print("Creating tables...")
        Base.metadata.create_all(bind=engine)
        # print("Tables created (or already exist).")

        # Optional: Verify database connection
        try:
            with SessionLocal() as db:
                db.execute(text("SELECT 1"))
                # print("Database connection successful!")
        except Exception as e:
            print(f"Database connection failed: {e}")

    app.add_middleware(GZipMiddleware, minimum_size=1000)


    # Include the main API router
    app.include_router(api_router)

    @app.on_event("startup")
    def startup_event():
        """
        Additional startup event to start background jobs/scheduler.
        """
        start_scheduler()

    # Mount static files
    app.mount("/static", StaticFiles(directory="static"), name="static")

    return app

