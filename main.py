"""
Entry Point Module

This module serves as the entry point for the FastAPI application.
It imports the application factory and runs the server using Uvicorn.
"""
from fastapi import FastAPI
from app.app import create_app  # Import the app from another file

# Create the FastAPI application instance
app = create_app()

if __name__ == "__main__":
    # Run the application using Uvicorn server
    # host="0.0.0.0" allows access from other devices/containers
    # reload=True enables auto-reloading on code changes (useful for development)
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)