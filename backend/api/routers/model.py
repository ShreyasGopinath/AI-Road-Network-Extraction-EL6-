"""
Model management router.
"""

from pathlib import Path
from typing import Optional
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from backend.api.schemas import ModelInfoResponse
from backend.inference import ModelLoader, RoadSegmentationPredictor
from backend.utils import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/model", tags=["model"])

# Global state
_model_loader: Optional[ModelLoader] = None


@router.post("/load")
async def load_model(checkpoint_path: Optional[str] = None):
    """
    Load the segmentation model.

    This endpoint initializes the Attention U-Net model with optional checkpoint.

    Args:
        checkpoint_path: Optional path to model checkpoint (.pth file)

    Returns:
        Model loading status and information
    """
    global _model_loader

    try:
        from backend.config import get_settings
        settings = get_settings()

        # Initialize model loader
        if _model_loader is None:
            _model_loader = ModelLoader(settings.model)

        # Determine checkpoint path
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
        model = _model_loader.load_model(
            checkpoint_path=checkpoint,
            device=settings.inference.device,
        )

        # Create predictor and set it globally
        predictor = RoadSegmentationPredictor(model, settings.inference)

        # Set predictor in predict router
        from backend.api.routers.predict import set_predictor
        set_predictor(predictor)

        return JSONResponse(
            content={
                "success": True,
                "message": "Model loaded successfully",
                "model_info": _model_loader.get_model_info(),
            }
        )

    except Exception as e:
        logger.error(f"Failed to load model: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Model loading failed: {str(e)}")


@router.get("/info", response_model=ModelInfoResponse)
async def get_model_info():
    """
    Get information about the loaded model.

    Returns:
        Model architecture, parameters, and status
    """
    if _model_loader is None:
        return ModelInfoResponse(status="not_loaded")

    info = _model_loader.get_model_info()
    return ModelInfoResponse(**info)


@router.get("/checkpoints")
async def list_checkpoints():
    """
    List available model checkpoints.

    Returns:
        List of checkpoint files in the checkpoints directory
    """
    try:
        from backend.config import get_settings
        checkpoint_dir = get_settings().paths.checkpoint_dir

        if not checkpoint_dir.exists():
            return {
                "success": True,
                "checkpoints": [],
                "message": "Checkpoint directory does not exist"
            }

        checkpoints = []
        for ext in ["*.pth", "*.pt", "*.ckpt"]:
            for ckpt in checkpoint_dir.glob(ext):
                checkpoints.append({
                    "name": ckpt.name,
                    "path": str(ckpt),
                    "size_mb": ckpt.stat().st_size / (1024 * 1024),
                })

        return {
            "success": True,
            "num_checkpoints": len(checkpoints),
            "checkpoints": checkpoints,
        }

    except Exception as e:
        logger.error(f"Failed to list checkpoints: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
