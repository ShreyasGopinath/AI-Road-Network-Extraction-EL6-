"""
Shortest path router for path finding operations.
"""

from fastapi import APIRouter, HTTPException, Depends

from backend.api.schemas import ShortestPathRequest, ShortestPathResponse
from backend.analytics import RoadAnalytics
from backend.utils import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/shortest-path", tags=["path-finding"])


def get_analytics():
    """Dependency to get analytics."""
    from backend.config import get_settings
    return RoadAnalytics(get_settings().analytics)


@router.post("", response_model=ShortestPathResponse)
async def find_shortest_path(
    request: ShortestPathRequest,
    analytics: RoadAnalytics = Depends(get_analytics),
):
    """
    Find shortest path between two nodes in the road network.

    This endpoint computes the shortest path using Dijkstra's algorithm
    with edge lengths as weights.

    Args:
        source_node: Starting node ID
        target_node: Destination node ID

    Returns:
        Shortest path information including:
        - List of node IDs in the path
        - Total path length
        - Number of nodes in path
        - Coordinates of path nodes
    """
    try:
        # Get current graph
        from backend.api.routers.graph import get_current_graph
        graph = get_current_graph()

        if graph is None:
            raise HTTPException(
                status_code=400,
                detail="No graph available. Call /graph first."
            )

        # Validate nodes exist
        if request.source_node not in graph.nodes():
            raise HTTPException(
                status_code=400,
                detail=f"Source node {request.source_node} not found in graph"
            )

        if request.target_node not in graph.nodes():
            raise HTTPException(
                status_code=400,
                detail=f"Target node {request.target_node} not found in graph"
            )

        logger.info(f"Finding shortest path from {request.source_node} to {request.target_node}")

        # Compute shortest path
        result = analytics.find_shortest_path(
            graph,
            request.source_node,
            request.target_node
        )

        if result is None:
            return ShortestPathResponse(
                success=False,
                error=f"No path exists between nodes {request.source_node} and {request.target_node}"
            )

        logger.info(f"Shortest path found: {len(result['path'])} nodes, length: {result['path_length']:.2f}")

        return ShortestPathResponse(
            success=True,
            path=result["path"],
            path_length=result["path_length"],
            num_nodes=result["num_nodes"],
            coordinates=result["coordinates"],
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Shortest path computation failed: {str(e)}", exc_info=True)
        return ShortestPathResponse(
            success=False,
            error=str(e)
        )


@router.get("/nodes")
async def get_available_nodes():
    """
    Get list of available nodes in the current graph.

    Returns:
        List of node IDs with their positions and types
    """
    try:
        from backend.api.routers.graph import get_current_graph
        graph = get_current_graph()

        if graph is None:
            raise HTTPException(
                status_code=400,
                detail="No graph available. Call /graph first."
            )

        nodes = []
        for node_id in graph.nodes():
            node_data = graph.nodes[node_id]
            nodes.append({
                "id": node_id,
                "position": list(node_data.get("pos", [0, 0])),
                "type": node_data.get("type", "unknown"),
                "degree": graph.degree(node_id),
            })

        return {
            "success": True,
            "num_nodes": len(nodes),
            "nodes": nodes[:100],  # Limit to first 100 for response size
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get nodes: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
