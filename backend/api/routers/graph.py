"""
Graph router for road network graph extraction.
"""

import base64
import numpy as np
from typing import Optional
from fastapi import APIRouter, HTTPException, Depends
from PIL import Image

from backend.api.schemas import GraphResponse, GraphNode, GraphEdge
from backend.graph import Skeletonizer, GraphBuilder
from backend.utils import get_logger
from backend.utils.visualization import visualize_skeleton, visualize_graph

logger = get_logger(__name__)
router = APIRouter(prefix="/graph", tags=["graph"])

# Global state
_skeletonizer: Optional[Skeletonizer] = None
_graph_builder: Optional[GraphBuilder] = None
_current_graph = None
_current_skeleton = None


def get_skeletonizer():
    """Dependency to get skeletonizer."""
    global _skeletonizer
    if _skeletonizer is None:
        from backend.config import get_settings
        _skeletonizer = Skeletonizer(get_settings().skeleton)
    return _skeletonizer


def get_graph_builder():
    """Dependency to get graph builder."""
    global _graph_builder
    if _graph_builder is None:
        from backend.config import get_settings
        _graph_builder = GraphBuilder(get_settings().graph)
    return _graph_builder


@router.post("", response_model=GraphResponse)
async def extract_graph(
    return_visualization: bool = True,
    skeletonizer: Skeletonizer = Depends(get_skeletonizer),
    graph_builder: GraphBuilder = Depends(get_graph_builder),
):
    """
    Extract road network graph from the last segmentation.

    This endpoint converts the segmentation mask into a graph structure
    representing the road network topology.

    Process:
    1. Skeletonize the segmentation mask
    2. Detect junctions and endpoints
    3. Build NetworkX graph
    4. Return graph structure

    Returns:
        Road network graph with nodes and edges
    """
    global _current_graph, _current_skeleton

    try:
        # Get last segmentation
        from backend.api.routers.predict import get_last_segmentation, get_last_image
        segmentation = get_last_segmentation()
        original_image = get_last_image()

        if segmentation is None:
            raise HTTPException(
                status_code=400,
                detail="No segmentation available. Call /predict first."
            )

        logger.info("Extracting road network graph")

        # Step 1: Skeletonization
        skeleton, skeleton_stats = skeletonizer.process(segmentation)
        _current_skeleton = skeleton

        # Step 2: Graph extraction
        graph, graph_stats = graph_builder.build_graph(skeleton)
        _current_graph = graph

        # Build response
        nodes = []
        for node_id in graph.nodes():
            node_data = graph.nodes[node_id]
            nodes.append(
                GraphNode(
                    id=node_id,
                    position=list(node_data.get("pos", [0, 0])),
                    type=node_data.get("type", "unknown"),
                    degree=graph.degree(node_id),
                )
            )

        edges = []
        for u, v, data in graph.edges(data=True):
            edges.append(
                GraphEdge(
                    source=u,
                    target=v,
                    length=data.get("length", 0),
                )
            )

        results = {
            "num_nodes": graph.number_of_nodes(),
            "num_edges": graph.number_of_edges(),
            "skeleton_stats": skeleton_stats,
        }

        # Save visualizations and generate paths
        from backend.config import get_settings
        from backend.utils import save_image
        output_dir = get_settings().paths.output_dir
        output_dir.mkdir(parents=True, exist_ok=True)

        # Generate and save visualizations
        if return_visualization and original_image is not None:
            # Graph visualization with coordinate scaling
            graph_viz = visualize_graph(original_image, graph, skeleton_shape=skeleton.shape)
            graph_filename = "graph_visualization.png"
            graph_path = output_dir / graph_filename
            save_image(graph_viz, graph_path)
            results["graph_path"] = f"/outputs/{graph_filename}"

            # Skeleton visualization
            skel_viz = visualize_skeleton(original_image, skeleton)
            skel_filename = "skeleton_visualization.png"
            skel_path = output_dir / skel_filename
            save_image(skel_viz, skel_path)
            results["skeleton_path"] = f"/outputs/{skel_filename}"

        logger.info(f"Graph extraction completed: {graph.number_of_nodes()} nodes, {graph.number_of_edges()} edges")

        return {
            "success": True,
            "message": "Graph extraction completed successfully",
            "results": results,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Graph extraction failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Graph extraction failed: {str(e)}")


def get_current_graph():
    """Get the current graph instance."""
    return _current_graph


def get_current_skeleton():
    """Get the current skeleton."""
    return _current_skeleton
