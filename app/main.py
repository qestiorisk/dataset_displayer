from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import datasets, health, multilingual_thinking, multilingual_thinking_edit
from app.config.settings import settings
from app.dao.database import create_db_and_tables


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""
    app = FastAPI(
        title="Datasets Displayer API",
        description="A FastAPI backend for reading and serving datasets from various sources",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc"
    )
    
    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Include routers
    app.include_router(health.router, tags=["Health"])
    app.include_router(datasets.router, prefix="/api", tags=["Datasets"])
    app.include_router(multilingual_thinking.router, prefix="/api", tags=["Multilingual Thinking"])
    app.include_router(multilingual_thinking_edit.router, tags=["Multilingual Thinking Edit"])
    
    return app


# Create FastAPI app instance
app = create_app()


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    create_db_and_tables()


@app.get("/")
async def root():
    """Root endpoint with basic information."""
    return {
        "message": "Welcome to Datasets Displayer API",
        "docs": "/docs",
        "redoc": "/redoc",
        "version": "1.0.0"
    }