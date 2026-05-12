"""
Main FastAPI application with modular routers.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException
from contextlib import asynccontextmanager

from backend.config import get_settings
from backend.api.routers import (
    health_router,
    model_router,
    predict_router,
    graph_router,
    analytics_router,
    shortest_path_router,
)
from backend.api.middleware import LoggingMiddleware, ErrorHandlingMiddleware
from backend.api.exceptions import (
    http_exception_handler,
    validation_exception_handler,
    general_exception_handler,
)
from backend.utils import setup_logger

# Initialize settings
settings = get_settings()

# Setup logging
logger = setup_logger(
    "road_extraction",
    log_file=settings.paths.log_dir / "app.log",
    level=20 if settings.debug else 30,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("=" * 60)
    logger.info("Starting Road Network Extraction API")
    logger.info("=" * 60)

    # Create directories
    settings.paths.create_directories()
    logger.info(f"Initialized directories")

    # Log configuration
    logger.info(f"Model: {settings.model.architecture} with {settings.model.encoder_name}")
    logger.info(f"Device: {settings.inference.device}")
    logger.info(f"Debug mode: {settings.debug}")

    yield

    # Shutdown
    logger.info("=" * 60)
    logger.info("Shutting down Road Network Extraction API")
    logger.info("=" * 60)


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.version,
    description="""
    ## Production-Grade Road Network Extraction API

    Automatic road network extraction from satellite imagery using deep learning and graph analysis.

    ### Features
    - **Attention U-Net Segmentation**: ResNet34 encoder with SCSE attention
    - **Graph Extraction**: NetworkX-based road network topology
    - **Comprehensive Analytics**: Connectivity, density, tortuosity metrics
    - **Path Finding**: Shortest path computation
    - **Async Operations**: High-performance async endpoints

    ### Workflow
    1. **Load Model**: `POST /model/load`
    2. **Predict**: `POST /predict` - Upload satellite image
    3. **Extract Graph**: `POST /graph` - Build road network
    4. **Analyze**: `POST /analytics` - Compute metrics
    5. **Find Paths**: `POST /shortest-path` - Path finding

    ### Documentation
    - **Swagger UI**: `/docs` (this page)
    - **ReDoc**: `/redoc`
    - **OpenAPI Schema**: `/openapi.json`
    """,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# Add middleware
app.add_middleware(ErrorHandlingMiddleware)
app.add_middleware(LoggingMiddleware)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Request-ID", "X-Process-Time"],
)

# Add exception handlers
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)

# Include routers
app.include_router(health_router, prefix="/api/v1")
app.include_router(model_router, prefix="/api/v1")
app.include_router(predict_router, prefix="/api/v1")
app.include_router(graph_router, prefix="/api/v1")
app.include_router(analytics_router, prefix="/api/v1")
app.include_router(shortest_path_router, prefix="/api/v1")

# Mount static files for outputs
app.mount("/outputs", StaticFiles(directory=str(settings.paths.output_dir)), name="outputs")


@app.get("/")
async def root():
    """
    Root endpoint with API information.
    """
    return {
        "name": settings.app_name,
        "version": settings.version,
        "status": "running",
        "documentation": {
            "swagger": "/docs",
            "redoc": "/redoc",
            "openapi": "/openapi.json",
        },
        "endpoints": {
            "health": "/api/v1/health",
            "model": "/api/v1/model",
            "predict": "/api/v1/predict",
            "graph": "/api/v1/graph",
            "analytics": "/api/v1/analytics",
            "shortest_path": "/api/v1/shortest-path",
        },
        "workflow": [
            "1. POST /api/v1/model/load - Load model",
            "2. POST /api/v1/predict - Upload image",
            "3. POST /api/v1/graph - Extract graph",
            "4. POST /api/v1/analytics - Compute metrics",
            "5. POST /api/v1/shortest-path - Find paths",
        ]
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level="info" if settings.debug else "warning",
        access_log=True,
    )
