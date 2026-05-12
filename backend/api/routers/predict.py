"""
Prediction router for segmentation operations.
"""

import io
import base64
import numpy as np
from pathlib import Path
from typing import Optional
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from PIL import Image

from backend.api.schemas import PredictionResponse
from backend.inference import RoadSegmentationPredictor
from backend.preprocessing import PostProcessor
from backend.utils import get_logger, save_image
from backend.utils.visualization import visualize_segmentation

logger = get_logger(__name__)
router = APIRouter(prefix="/predict", tags=["prediction"])

# Global state
_predictor: Optional[RoadSegmentationPredictor] = None
_postprocessor: Optional[PostProcessor] = None
_last_segmentation: Optional[np.ndarray] = None
_last_image: Optional[np.ndarray] = None


def get_predictor():
    """Dependency to get predictor."""
    if _predictor is None:
        raise HTTPException(status_code=503, detail="Model not loaded. Call /model/load first.")
    return _predictor


def get_postprocessor():
    """Dependency to get postprocessor."""
    global _postprocessor
    if _postprocessor is None:
        from backend.config import get_settings
        _postprocessor = PostProcessor(get_settings().postprocess)
    return _postprocessor


@router.post("", response_model=PredictionResponse)
async def predict_segmentation(
    file: UploadFile = File(..., description="Satellite image file"),
    return_visualization: bool = True,
    return_probability: bool = False,
    apply_postprocessing: bool = True,
    save_output: bool = False,
    predictor: RoadSegmentationPredictor = Depends(get_predictor),
    postprocessor: PostProcessor = Depends(get_postprocessor),
):
    """
    Perform road segmentation on uploaded satellite image.

    This endpoint performs semantic segmentation to identify roads in the image.

    Args:
        file: Satellite image (JPG, PNG)
        return_visualization: Return visualization overlay
        return_probability: Return probability map
        apply_postprocessing: Apply morphological post-processing
        save_output: Save results to disk

    Returns:
        Segmentation results with optional visualizations
    """
    global _last_segmentation, _last_image

    try:
        # Validate file type
        if not file.content_type.startswith("image/"):
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type: {file.content_type}. Expected image file."
            )

        # Read and decode image
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert("RGB")
        image_array = np.array(image)

        logger.info(f"Processing image: {file.filename}, shape: {image_array.shape}")

        # Store for later use
        _last_image = image_array

        # Perform segmentation
        if return_probability:
            segmentation_mask, prob_map = predictor.predict(
                image_array, return_probability=True
            )
        else:
            segmentation_mask = predictor.predict(image_array, return_probability=False)
            prob_map = None

        # Post-processing
        if apply_postprocessing:
            processed_mask, postprocess_stats = postprocessor.process(segmentation_mask)
        else:
            processed_mask = segmentation_mask
            postprocess_stats = {}

        # Store for graph extraction
        _last_segmentation = processed_mask

        # Build results
        results = {
            "image_shape": list(image_array.shape),
            "segmentation_shape": list(processed_mask.shape),
            "road_pixels": int(np.sum(processed_mask > 0)),
            "road_percentage": float(np.sum(processed_mask > 0) / processed_mask.size * 100),
        }

        if apply_postprocessing:
            results["postprocess_stats"] = postprocess_stats

        # Save outputs and generate paths
        from backend.config import get_settings
        output_dir = get_settings().paths.output_dir
        output_dir.mkdir(parents=True, exist_ok=True)

        # Save segmentation mask
        seg_filename = f"segmentation_{file.filename}"
        seg_path = output_dir / seg_filename
        save_image(processed_mask, seg_path, color_mode="GRAY")
        results["segmentation_path"] = f"/outputs/{seg_filename}"

        # Generate and save overlay visualization
        if return_visualization:
            seg_viz = visualize_segmentation(image_array, processed_mask)
            overlay_filename = f"overlay_{file.filename}"
            overlay_path = output_dir / overlay_filename
            save_image(seg_viz, overlay_path)
            results["overlay_path"] = f"/outputs/{overlay_filename}"
            results["visualization"] = base64.b64encode(
                Image.fromarray(seg_viz).tobytes()
            ).decode()

        if return_probability and prob_map is not None:
            results["probability_map_shape"] = list(prob_map.shape)

        logger.info("Segmentation completed successfully")

        return PredictionResponse(
            success=True,
            message="Segmentation completed successfully",
            results=results,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Segmentation failed: {str(e)}", exc_info=True)
        return PredictionResponse(
            success=False,
            message="Segmentation failed",
            error=str(e),
        )


def set_predictor(predictor: RoadSegmentationPredictor):
    """Set the global predictor instance."""
    global _predictor
    _predictor = predictor


def get_last_segmentation() -> Optional[np.ndarray]:
    """Get the last segmentation result."""
    return _last_segmentation


def get_last_image() -> Optional[np.ndarray]:
    """Get the last processed image."""
    return _last_image
