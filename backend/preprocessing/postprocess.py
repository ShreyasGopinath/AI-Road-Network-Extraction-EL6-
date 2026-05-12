"""
Post-processing operations for segmentation masks.
"""

import cv2
import numpy as np
from typing import Tuple

from backend.config import PostProcessConfig
from backend.utils.logger import get_logger

logger = get_logger(__name__)


class PostProcessor:
    """Handles post-processing of segmentation masks."""

    def __init__(self, config: PostProcessConfig):
        """
        Initialize post-processor.

        Args:
            config: Post-processing configuration
        """
        self.config = config
        self.kernel = cv2.getStructuringElement(
            cv2.MORPH_ELLIPSE,
            (config.morphology_kernel_size, config.morphology_kernel_size)
        )

    def apply_morphology(self, mask: np.ndarray) -> np.ndarray:
        """
        Apply morphological operations to clean up the mask.

        Args:
            mask: Binary segmentation mask

        Returns:
            Cleaned mask
        """
        result = mask.copy()

        # Morphological closing (fill small holes)
        if self.config.apply_closing:
            result = cv2.morphologyEx(
                result,
                cv2.MORPH_CLOSE,
                self.kernel,
                iterations=self.config.morphology_iterations
            )
            logger.debug("Applied morphological closing")

        # Morphological opening (remove small noise)
        if self.config.apply_opening:
            result = cv2.morphologyEx(
                result,
                cv2.MORPH_OPEN,
                self.kernel,
                iterations=self.config.morphology_iterations
            )
            logger.debug("Applied morphological opening")

        return result

    def remove_small_components(
        self,
        mask: np.ndarray,
        min_area: int = None
    ) -> Tuple[np.ndarray, int]:
        """
        Remove small connected components from the mask.

        Args:
            mask: Binary segmentation mask
            min_area: Minimum area threshold (uses config if None)

        Returns:
            Tuple of (cleaned_mask, num_components_removed)
        """
        if min_area is None:
            min_area = self.config.min_area_threshold

        # Find connected components
        num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(
            mask, connectivity=8
        )

        # Create output mask
        cleaned_mask = np.zeros_like(mask)
        components_removed = 0

        # Keep components larger than threshold (skip background label 0)
        for i in range(1, num_labels):
            area = stats[i, cv2.CC_STAT_AREA]
            if area >= min_area:
                cleaned_mask[labels == i] = 255
            else:
                components_removed += 1

        logger.info(f"Removed {components_removed} small components (< {min_area} pixels)")

        return cleaned_mask, components_removed

    def fill_holes(self, mask: np.ndarray) -> np.ndarray:
        """
        Fill holes in the binary mask.

        Args:
            mask: Binary segmentation mask

        Returns:
            Mask with holes filled
        """
        # Find contours
        contours, _ = cv2.findContours(
            mask,
            cv2.RETR_CCOMP,
            cv2.CHAIN_APPROX_SIMPLE
        )

        # Fill contours
        filled_mask = mask.copy()
        cv2.drawContours(filled_mask, contours, -1, 255, -1)

        logger.debug("Filled holes in mask")

        return filled_mask

    def process(self, mask: np.ndarray) -> Tuple[np.ndarray, dict]:
        """
        Apply full post-processing pipeline.

        Args:
            mask: Binary segmentation mask

        Returns:
            Tuple of (processed_mask, processing_stats)
        """
        logger.info("Starting post-processing pipeline")

        # Ensure binary mask
        if mask.max() > 1:
            mask = (mask > 127).astype(np.uint8) * 255

        # Apply morphological operations
        processed = self.apply_morphology(mask)

        # Remove small components
        processed, components_removed = self.remove_small_components(processed)

        # Fill holes
        processed = self.fill_holes(processed)

        # Calculate statistics
        original_pixels = np.sum(mask > 0)
        processed_pixels = np.sum(processed > 0)

        stats = {
            "original_road_pixels": int(original_pixels),
            "processed_road_pixels": int(processed_pixels),
            "components_removed": components_removed,
            "pixel_change_ratio": float(processed_pixels / original_pixels) if original_pixels > 0 else 0.0
        }

        logger.info(f"Post-processing completed: {stats}")

        return processed, stats

    def get_config(self) -> dict:
        """
        Get post-processing configuration.

        Returns:
            Configuration dictionary
        """
        return {
            "kernel_size": self.config.morphology_kernel_size,
            "iterations": self.config.morphology_iterations,
            "min_area_threshold": self.config.min_area_threshold,
            "apply_closing": self.config.apply_closing,
            "apply_opening": self.config.apply_opening,
        }
