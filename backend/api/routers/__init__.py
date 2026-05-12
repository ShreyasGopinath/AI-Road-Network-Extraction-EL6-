"""API routers for the road network extraction system."""

from .health import router as health_router
from .model import router as model_router
from .predict import router as predict_router
from .graph import router as graph_router
from .analytics import router as analytics_router
from .shortest_path import router as shortest_path_router

__all__ = [
    "health_router",
    "model_router",
    "predict_router",
    "graph_router",
    "analytics_router",
    "shortest_path_router",
]
