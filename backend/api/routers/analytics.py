"""
Analytics router for road network metrics and analysis.
"""

from typing import Optional
from fastapi import APIRouter, HTTPException, Depends

from backend.api.schemas import AnalyticsResponse
from backend.analytics import RoadAnalytics
from backend.utils import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/analytics", tags=["analytics"])

# Global state
_analytics: Optional[RoadAnalytics] = None


def get_analytics():
    """Dependency to get analytics."""
    global _analytics
    if _analytics is None:
        from backend.config import get_settings
        _analytics = RoadAnalytics(get_settings().analytics)
    return _analytics


@router.post("", response_model=AnalyticsResponse)
async def compute_analytics(
    analytics: RoadAnalytics = Depends(get_analytics),
):
    """
    Compute comprehensive analytics for the road network.

    This endpoint analyzes the extracted graph and computes various metrics:

    **Basic Metrics:**
    - Number of nodes and edges
    - Average degree
    - Connected components

    **Connectivity Metrics:**
    - Node/edge connectivity
    - Clustering coefficient
    - Component sizes

    **Density Metrics:**
    - Total road length
    - Road density (length per area)
    - Node density

    **Tortuosity Metrics:**
    - Path straightness
    - Average tortuosity
    - Tortuosity distribution

    **Centrality Metrics:**
    - Degree centrality
    - Betweenness centrality
    - Important nodes

    Returns:
        Comprehensive analytics results
    """
    try:
        # Get current graph
        from backend.api.routers.graph import get_current_graph
        from backend.api.routers.predict import get_last_image

        graph = get_current_graph()
        image = get_last_image()

        if graph is None:
            raise HTTPException(
                status_code=400,
                detail="No graph available. Call /graph first."
            )

        if image is None:
            raise HTTPException(
                status_code=400,
                detail="No image available. Call /predict first."
            )

        logger.info("Computing road network analytics")

        # Compute all analytics
        image_shape = image.shape[:2]
        analytics_results = analytics.analyze(graph, image_shape)

        logger.info("Analytics computation completed")

        return {
            "success": True,
            "message": "Analytics computed successfully",
            "results": analytics_results,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Analytics computation failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Analytics failed: {str(e)}")


@router.get("/metrics")
async def get_available_metrics():
    """
    Get list of available analytics metrics.

    Returns:
        Dictionary of available metric categories and their descriptions
    """
    return {
        "basic_metrics": {
            "description": "Basic graph statistics",
            "metrics": [
                "num_nodes",
                "num_edges",
                "average_degree",
                "num_connected_components",
            ]
        },
        "connectivity_metrics": {
            "description": "Network connectivity analysis",
            "metrics": [
                "node_connectivity",
                "edge_connectivity",
                "average_clustering",
                "largest_component_size",
            ]
        },
        "density_metrics": {
            "description": "Road density measurements",
            "metrics": [
                "total_road_length",
                "road_density",
                "node_density",
            ]
        },
        "tortuosity_metrics": {
            "description": "Path straightness analysis",
            "metrics": [
                "average_tortuosity",
                "max_tortuosity",
                "min_tortuosity",
            ]
        },
        "centrality_metrics": {
            "description": "Node importance measures",
            "metrics": [
                "degree_centrality",
                "betweenness_centrality",
            ]
        }
    }
