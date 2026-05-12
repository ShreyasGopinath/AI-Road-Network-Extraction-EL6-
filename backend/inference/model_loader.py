"""
Model loader for Attention U-Net segmentation model.
"""

import torch
from pathlib import Path
from typing import Optional
import segmentation_models_pytorch as smp

from backend.config import ModelConfig
from backend.utils.logger import get_logger

logger = get_logger(__name__)


class ModelLoader:
    """Handles loading and management of segmentation models."""

    def __init__(self, config: ModelConfig):
        """
        Initialize model loader.

        Args:
            config: Model configuration
        """
        self.config = config
        self.model: Optional[torch.nn.Module] = None

    def load_model(
        self,
        checkpoint_path: Optional[Path] = None,
        device: str = "cuda"
    ) -> torch.nn.Module:
        """
        Load segmentation model with optional checkpoint.

        Args:
            checkpoint_path: Path to model checkpoint file
            device: Device to load model on ('cuda' or 'cpu')

        Returns:
            Loaded model

        Raises:
            FileNotFoundError: If checkpoint file doesn't exist
            RuntimeError: If model loading fails
        """
        try:
            logger.info(f"Loading model: {self.config.architecture} with {self.config.encoder_name} encoder")

            # Create model based on architecture
            if self.config.architecture.lower() == "unet":
                model = smp.Unet(
                    encoder_name=self.config.encoder_name,
                    encoder_weights=self.config.encoder_weights if checkpoint_path is None else None,
                    in_channels=self.config.in_channels,
                    classes=self.config.classes,
                    activation=self.config.activation,
                    decoder_attention_type=self.config.attention_type
                )
            elif self.config.architecture.lower() == "unetplusplus":
                model = smp.UnetPlusPlus(
                    encoder_name=self.config.encoder_name,
                    encoder_weights=self.config.encoder_weights if checkpoint_path is None else None,
                    in_channels=self.config.in_channels,
                    classes=self.config.classes,
                    activation=self.config.activation,
                    decoder_attention_type=self.config.attention_type
                )
            else:
                raise ValueError(f"Unsupported architecture: {self.config.architecture}")

            # Load checkpoint if provided
            if checkpoint_path:
                checkpoint_path = Path(checkpoint_path)
                if not checkpoint_path.exists():
                    raise FileNotFoundError(f"Checkpoint not found: {checkpoint_path}")

                logger.info(f"Loading checkpoint from: {checkpoint_path}")
                checkpoint = torch.load(checkpoint_path, map_location=device)

                # Handle different checkpoint formats
                if isinstance(checkpoint, dict):
                    if "model_state_dict" in checkpoint:
                        model.load_state_dict(checkpoint["model_state_dict"])
                    elif "state_dict" in checkpoint:
                        model.load_state_dict(checkpoint["state_dict"])
                    else:
                        model.load_state_dict(checkpoint)
                else:
                    model.load_state_dict(checkpoint)

                logger.info("Checkpoint loaded successfully")

            # Move model to device
            device = torch.device(device if torch.cuda.is_available() else "cpu")
            model = model.to(device)
            model.eval()

            self.model = model
            logger.info(f"Model loaded successfully on {device}")

            return model

        except Exception as e:
            logger.error(f"Failed to load model: {str(e)}")
            raise RuntimeError(f"Model loading failed: {str(e)}")

    def get_model(self) -> torch.nn.Module:
        """
        Get the loaded model.

        Returns:
            Loaded model

        Raises:
            RuntimeError: If model hasn't been loaded yet
        """
        if self.model is None:
            raise RuntimeError("Model not loaded. Call load_model() first.")
        return self.model

    def get_model_info(self) -> dict:
        """
        Get information about the loaded model.

        Returns:
            Dictionary with model information
        """
        if self.model is None:
            return {"status": "not_loaded"}

        total_params = sum(p.numel() for p in self.model.parameters())
        trainable_params = sum(p.numel() for p in self.model.parameters() if p.requires_grad)

        return {
            "status": "loaded",
            "architecture": self.config.architecture,
            "encoder": self.config.encoder_name,
            "attention_type": self.config.attention_type,
            "total_parameters": total_params,
            "trainable_parameters": trainable_params,
            "input_channels": self.config.in_channels,
            "output_classes": self.config.classes,
        }
