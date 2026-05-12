"""
Predictor for road segmentation inference.
"""

import torch
import numpy as np
from typing import Union, Tuple
from pathlib import Path

from backend.config import InferenceConfig
from backend.utils.logger import get_logger
from backend.utils.image_utils import load_image, normalize_image

logger = get_logger(__name__)


class RoadSegmentationPredictor:
    """Handles inference for road segmentation."""

    def __init__(
        self,
        model: torch.nn.Module,
        config: InferenceConfig
    ):
        """
        Initialize predictor.

        Args:
            model: Loaded segmentation model
            config: Inference configuration
        """
        self.model = model
        self.config = config
        self.device = torch.device(config.device if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)
        self.model.eval()

        logger.info(f"Predictor initialized on device: {self.device}")

    def preprocess_image(self, image: np.ndarray) -> torch.Tensor:
        """
        Preprocess image for model input.

        Args:
            image: Input image as numpy array (H, W, C)

        Returns:
            Preprocessed tensor (1, C, H, W)
        """
        # Normalize image
        normalized = normalize_image(
            image,
            mean=self.config.normalize_mean,
            std=self.config.normalize_std
        )

        # Convert to tensor and add batch dimension
        tensor = torch.from_numpy(normalized).permute(2, 0, 1).unsqueeze(0)
        tensor = tensor.to(self.device)

        return tensor

    def postprocess_output(self, output: torch.Tensor) -> np.ndarray:
        """
        Postprocess model output to binary mask.

        Args:
            output: Model output tensor (1, 1, H, W)

        Returns:
            Binary mask as numpy array (H, W)
        """
        # Apply sigmoid if needed
        if output.shape[1] == 1:
            output = torch.sigmoid(output)

        # Convert to numpy and remove batch/channel dimensions
        mask = output.squeeze().cpu().detach().numpy()

        # Apply threshold
        binary_mask = (mask > self.config.threshold).astype(np.uint8) * 255

        return binary_mask

    @torch.no_grad()
    def predict(
        self,
        image: Union[np.ndarray, str, Path],
        return_probability: bool = False
    ) -> Union[np.ndarray, Tuple[np.ndarray, np.ndarray]]:
        """
        Perform segmentation prediction on an image.

        Args:
            image: Input image (numpy array or path to image file)
            return_probability: If True, return both binary mask and probability map

        Returns:
            Binary segmentation mask, or tuple of (binary_mask, probability_map)

        Raises:
            ValueError: If image format is invalid
        """
        try:
            # Load image if path is provided
            if isinstance(image, (str, Path)):
                image = load_image(
                    image,
                    target_size=self.config.image_size,
                    color_mode="RGB"
                )
            elif isinstance(image, np.ndarray):
                # Resize if needed
                if image.shape[:2] != self.config.image_size[::-1]:
                    import cv2
                    image = cv2.resize(image, self.config.image_size)
            else:
                raise ValueError(f"Unsupported image type: {type(image)}")

            logger.info(f"Running inference on image with shape: {image.shape}")

            # Preprocess
            input_tensor = self.preprocess_image(image)

            # Inference
            output = self.model(input_tensor)

            # Get probability map
            if output.shape[1] == 1:
                prob_map = torch.sigmoid(output).squeeze().cpu().detach().numpy()
            else:
                prob_map = output.squeeze().cpu().detach().numpy()

            # Get binary mask
            binary_mask = (prob_map > self.config.threshold).astype(np.uint8) * 255

            logger.info("Inference completed successfully")

            if return_probability:
                return binary_mask, prob_map
            return binary_mask

        except Exception as e:
            logger.error(f"Prediction failed: {str(e)}")
            raise

    @torch.no_grad()
    def predict_batch(
        self,
        images: list[np.ndarray],
        return_probability: bool = False
    ) -> Union[list[np.ndarray], Tuple[list[np.ndarray], list[np.ndarray]]]:
        """
        Perform batch prediction on multiple images.

        Args:
            images: List of input images
            return_probability: If True, return both binary masks and probability maps

        Returns:
            List of binary masks, or tuple of (binary_masks, probability_maps)
        """
        binary_masks = []
        prob_maps = []

        for image in images:
            if return_probability:
                mask, prob = self.predict(image, return_probability=True)
                binary_masks.append(mask)
                prob_maps.append(prob)
            else:
                mask = self.predict(image, return_probability=False)
                binary_masks.append(mask)

        if return_probability:
            return binary_masks, prob_maps
        return binary_masks

    def get_inference_stats(self) -> dict:
        """
        Get inference configuration statistics.

        Returns:
            Dictionary with inference stats
        """
        return {
            "device": str(self.device),
            "image_size": self.config.image_size,
            "threshold": self.config.threshold,
            "batch_size": self.config.batch_size,
        }
