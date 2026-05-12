"""
Health check router.
"""

import psutil
import torch
from datetime import datetime
from fastapi import APIRouter

from backend.api.schemas import HealthResponse
from backend.config import get_settings
from backend.utils import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/health", tags=["health"])


@router.get("", response_model=HealthResponse)
async def health_check():
    """
    Comprehensive health check endpoint.

    Returns system status, resource usage, and service availability.
    """
    settings = get_settings()

    # Check if model is loaded
    from backend.api.routers.model import _model_loader
    model_loaded = _model_loader is not None and _model_loader.model is not None

    return HealthResponse(
        status="healthy",
        version=settings.version,
        model_loaded=model_loaded,
    )


@router.get("/detailed")
async def detailed_health_check():
    """
    Detailed health check with system metrics.

    Returns:
        Comprehensive system health information including:
        - CPU usage
        - Memory usage
        - GPU availability
        - Model status
        - Disk usage
    """
    settings = get_settings()

    # System metrics
    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')

    # GPU info
    gpu_available = torch.cuda.is_available()
    gpu_info = {}
    if gpu_available:
        gpu_info = {
            "device_count": torch.cuda.device_count(),
            "current_device": torch.cuda.current_device(),
            "device_name": torch.cuda.get_device_name(0),
            "memory_allocated": torch.cuda.memory_allocated(0) / 1024**3,  # GB
            "memory_reserved": torch.cuda.memory_reserved(0) / 1024**3,  # GB
        }

    # Model status
    from backend.api.routers.model import _model_loader
    model_status = "not_loaded"
    if _model_loader is not None:
        model_info = _model_loader.get_model_info()
        model_status = model_info.get("status", "unknown")

    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": settings.version,
        "system": {
            "cpu_percent": cpu_percent,
            "memory": {
                "total_gb": memory.total / 1024**3,
                "available_gb": memory.available / 1024**3,
                "percent": memory.percent,
            },
            "disk": {
                "total_gb": disk.total / 1024**3,
                "free_gb": disk.free / 1024**3,
                "percent": disk.percent,
            },
        },
        "gpu": {
            "available": gpu_available,
            **gpu_info
        },
        "model": {
            "status": model_status,
            "device": settings.inference.device,
        },
    }


@router.get("/ready")
async def readiness_check():
    """
    Kubernetes-style readiness probe.

    Returns 200 if service is ready to accept requests.
    """
    from backend.api.routers.model import _model_loader

    if _model_loader is None or _model_loader.model is None:
        return {
            "ready": False,
            "reason": "Model not loaded"
        }

    return {
        "ready": True,
        "message": "Service is ready"
    }


@router.get("/live")
async def liveness_check():
    """
    Kubernetes-style liveness probe.

    Returns 200 if service is alive.
    """
    return {
        "alive": True,
        "timestamp": datetime.utcnow().isoformat()
    }
