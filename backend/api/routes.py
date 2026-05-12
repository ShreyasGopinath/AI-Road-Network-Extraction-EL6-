"""
FastAPI routes for road network extraction API.
"""

import io
import base64
import numpy as np
from pathlib import Path
from typing import Optional
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import JSONResponse
from PIL import Image

from backend.api.schemas import (
    HealthResponse,
    PredictionRequest,
    PredictionResponse,
    ShortestPathRequest,
    ShortestPathResponse,
    ModelInfoResponse,
)
from backend.config import get_settings
from backend.inference import ModelLoader, RoadSegmentationPredictor
from backend.preprocessing import PostProcessor
from backend.graph import Skeletonizer, GraphBuilder
from backend.analytics import RoadAnalytics
from backend.utils import get_logger, save_image
from backend.utils.visualization import (
    visualize_segmentation,
    visualize_skeleton,
    visualize_graph,
)

logger = get_logger(__name__)
router = APIRouter()

# Global state for model and processors
_model_loader: Optional[ModelLoader] = None
_predictor: Optional[RoadSegmentationPredictor] = None
_postprocessor: Optional[PostProcessor] = None
_skeletonizer: Optional[Skeletonizer] = None
_graph_builder: Optional[GraphBuilder] = None
_analytics: Optional[RoadAnalytics] = None
_current_graph = None
_current_image_shape = None


def get_model_loader():
    """Dependency to get model loader."""
    global _model_loader
    if _model_loader is None:
        settings = get_settings()
        _model_loader = ModelLoader(settings.model)
    return _model_loader


def get_predictor():
    """Dependency to get predictor."""
    global _predictor
    if _predictor is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    return _predictor


def get_postprocessor():
    """Dependency to get postprocessor."""
    global _postprocessor
    if _postprocessor is None:
        settings = get_settings()
        _postprocessor = PostProcessor(settings.postprocess)
    return _postprocessor


def get_skeletonizer():
    """Dependency to get skeletonizer."""
    global _skeletonizer
    if _skeletonizer is None:
        settings = get_settings()
        _skeletonizer = Skeletonizer(settings.skeleton)
    return _skeletonizer


def get_graph_builder():
    """Dependency to get graph builder."""
    global _graph_builder
    if _graph_builder is None:
        settings = get_settings()
        _graph_builder = GraphBuilder(settings.graph)
    return _graph_builder


def get_analytics():
    """Dependency to get analytics."""
    global _analytics
    if _analytics is None:
        settings = get_settings()
        _analytics = RoadAnalytics(settings.analytics)
    return _analytics


def image_to_base64(image: np.ndarray) -> str:
    """Convert numpy image to base64 string."""
    pil_image = Image.fromarray(image)
    buffer = io.BytesIO()
    pil_image.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    settings = get_settings()
    return HealthResponse(
        status="healthy",
        version=settings.version,
        model_loaded=_predictor is not None,
    )


@router.get("/model/info", response_model=ModelInfoResponse)
async def get_model_info(model_loader: ModelLoader = Depends(get_model_loader)):
    """Get information about the loaded model."""
    info = model_loader.get_model_info()
    return ModelInfoResponse(**info)


@router.post("/model/load")
async def load_model(
    checkpoint_path: Optional[str] = None,
    model_loader: ModelLoader = Depends(get_model_loader),
):
    """Load the segmentation model."""
    global _predictor

    try:
        settings = get_settings()

        # Use provided checkpoint or default
        if checkpoint_path:
            checkpoint = Path(checkpoint_path)
        else:
            # Look for checkpoint in default directory
            checkpoint_dir = settings.paths.checkpoint_dir
            checkpoints = list(checkpoint_dir.glob("*.pth")) + list(checkpoint_dir.glob("*.pt"))

            if checkpoints:
                checkpoint = checkpoints[0]
                logger.info(f"Using checkpoint: {checkpoint}")
            else:
                checkpoint = None
                logger.info("No checkpoint found, loading model with pretrained weights")

        # Load model
        model = model_loader.load_model(
            checkpoint_path=checkpoint,
            device=settings.inference.device,
        )

        # Create predictor
        _predictor = RoadSegmentationPredictor(model, settings.inference)

        return JSONResponse(
            content={
                "success": True,
                "message": "Model loaded successfully",
                "model_info": model_loader.get_model_info(),
            }
        )

    except Exception as e:
        logger.error(f"Failed to load model: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Model loading failed: {str(e)}")


@router.post("/predict", response_model=PredictionResponse)
async def predict(
    file: UploadFile = File(...),
    return_visualization: bool = True,
    return_probability: bool = False,
    apply_postprocessing: bool = True,
    extract_graph: bool = True,
    compute_analytics: bool = True,
    predictor: RoadSegmentationPredictor = Depends(get_predictor),
    postprocessor: PostProcessor = Depends(get_postprocessor),
    skeletonizer: Skeletonizer = Depends(get_skeletonizer),
    graph_builder: GraphBuilder = Depends(get_graph_builder),
    analytics: RoadAnalytics = Depends(get_analytics),
):
    """
    Perform road network extraction on uploaded image.

    Complete pipeline:
    1. Segmentation
    2. Post-processing
    3. Skeletonization
    4. Graph extraction
    5. Analytics computation
    """
    global _current_graph, _current_image_shape

    try:
        # Read and decode image
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert("RGB")
        image_array = np.array(image)
        _current_image_shape = image_array.shape[:2]

        logger.info(f"Processing image: {file.filename}, shape: {image_array.shape}")

        results = {}

        # Step 1: Segmentation
        logger.info("Step 1: Running segmentation")
        if return_probability:
            segmentation_mask, prob_map = predictor.predict(
                image_array, return_probability=True
            )
            results["probability_map_shape"] = prob_map.shape
        else:
            segmentation_mask = predictor.predict(image_array, return_probability=False)

        results["segmentation_shape"] = segmentation_mask.shape

        # Step 2: Post-processing
        if apply_postprocessing:
            logger.info("Step 2: Applying post-processing")
            processed_mask, postprocess_stats = postprocessor.process(segmentation_mask)
            results["postprocess_stats"] = postprocess_stats
        else:
            processed_mask = segmentation_mask

        # Step 3: Skeletonization
        logger.info("Step 3: Skeletonizing road mask")
        skeleton, skeleton_stats = skeletonizer.process(processed_mask)
        results["skeleton_stats"] = skeleton_stats

        # Step 4: Graph extraction
        if extract_graph:
            logger.info("Step 4: Extracting road network graph")
            graph, graph_stats = graph_builder.build_graph(skeleton)
            _current_graph = graph
            results["graph_stats"] = graph_stats

            # Convert graph to serializable format
            results["graph"] = {
                "num_nodes": graph.number_of_nodes(),
                "num_edges": graph.number_of_edges(),
                "nodes": [
                    {
                        "id": node,
                        "position": list(graph.nodes[node].get("pos", [0, 0])),
                        "type": graph.nodes[node].get("type", "unknown"),
                        "degree": graph.degree(node),
                    }
                    for node in list(graph.nodes())[:100]  # Limit for response size
                ],
                "edges": [
                    {
                        "source": u,
                        "target": v,
                        "length": data.get("length", 0),
                    }
                    for u, v, data in list(graph.edges(data=True))[:100]
                ],
            }

        # Step 5: Analytics
        if compute_analytics and extract_graph:
            logger.info("Step 5: Computing analytics")
            analytics_results = analytics.analyze(graph, _current_image_shape)
            results["analytics"] = analytics_results

        # Generate visualizations
        if return_visualization:
            logger.info("Generating visualizations")
            visualizations = {}

            # Segmentation overlay
            seg_viz = visualize_segmentation(image_array, processed_mask)
            visualizations["segmentation"] = image_to_base64(seg_viz)

            # Skeleton overlay
            skel_viz = visualize_skeleton(image_array, skeleton)
            visualizations["skeleton"] = image_to_base64(skel_viz)

            # Graph overlay
            if extract_graph:
                graph_viz = visualize_graph(image_array, graph)
                visualizations["graph"] = image_to_base64(graph_viz)

            results["visualizations"] = visualizations

        logger.info("Processing completed successfully")

        return PredictionResponse(
            success=True,
            message="Road network extraction completed successfully",
            results=results,
        )

    except Exception as e:
        logger.error(f"Prediction failed: {str(e)}")
        return PredictionResponse(
            success=False,
            message="Prediction failed",
            error=str(e),
        )


@router.post("/graph/shortest-path", response_model=ShortestPathResponse)
async def compute_shortest_path(
    request: ShortestPathRequest,
    analytics: RoadAnalytics = Depends(get_analytics),
):
    """Compute shortest path between two nodes in the current graph."""
    global _current_graph

    if _current_graph is None:
        raise HTTPException(
            status_code=400,
            detail="No graph available. Run prediction with extract_graph=True first.",
        )

    try:
        result = analytics.find_shortest_path(
            _current_graph, request.source_node, request.target_node
        )

        if result is None:
            return ShortestPathResponse(
                success=False,
                error=f"No path found between nodes {request.source_node} and {request.target_node}",
            )

        return ShortestPathResponse(
            success=True,
            path=result["path"],
            path_length=result["path_length"],
            num_nodes=result["num_nodes"],
            coordinates=result["coordinates"],
        )

    except Exception as e:
        logger.error(f"Shortest path computation failed: {str(e)}")
        return ShortestPathResponse(success=False, error=str(e))


@router.get("/config")
async def get_config():
    """Get current configuration."""
    settings = get_settings()
    return {
        "model": settings.model.model_dump(),
        "inference": settings.inference.model_dump(),
        "postprocess": settings.postprocess.model_dump(),
        "skeleton": settings.skeleton.model_dump(),
        "graph": settings.graph.model_dump(),
        "analytics": settings.analytics.model_dump(),
    }
