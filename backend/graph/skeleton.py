"""
Skeletonization operations for road network extraction.
"""

import numpy as np
from skimage.morphology import skeletonize, remove_small_objects
from scipy import ndimage
from typing import Tuple

from backend.config import SkeletonConfig
from backend.utils.logger import get_logger

logger = get_logger(__name__)


class Skeletonizer:
    """Handles skeletonization of binary road masks."""

    def __init__(self, config: SkeletonConfig):
        """
        Initialize skeletonizer.

        Args:
            config: Skeletonization configuration
        """
        self.config = config

    def skeletonize_mask(self, mask: np.ndarray) -> np.ndarray:
        """
        Convert binary mask to skeleton.

        Args:
            mask: Binary road mask

        Returns:
            Skeleton as binary image
        """
        # Ensure binary mask
        binary_mask = (mask > 0).astype(bool)

        # Apply skeletonization
        if self.config.method.lower() == "zhang":
            skeleton = skeletonize(binary_mask, method="zhang")
        elif self.config.method.lower() == "lee":
            skeleton = skeletonize(binary_mask, method="lee")
        else:
            logger.warning(f"Unknown method {self.config.method}, using zhang")
            skeleton = skeletonize(binary_mask, method="zhang")

        # Convert to uint8
        skeleton = (skeleton * 255).astype(np.uint8)

        logger.info(f"Skeletonization completed using {self.config.method} method")

        return skeleton

    def prune_branches(
        self,
        skeleton: np.ndarray,
        prune_length: int = None
    ) -> Tuple[np.ndarray, int]:
        """
        Prune short branches from skeleton.

        Args:
            skeleton: Binary skeleton image
            prune_length: Maximum length of branches to prune (uses config if None)

        Returns:
            Tuple of (pruned_skeleton, num_pixels_removed)
        """
        if prune_length is None:
            prune_length = self.config.prune_length

        # Convert to binary
        binary_skel = (skeleton > 0).astype(np.uint8)

        # Find endpoints (pixels with only one neighbor)
        kernel = np.array([[1, 1, 1],
                          [1, 0, 1],
                          [1, 1, 1]], dtype=np.uint8)

        neighbor_count = ndimage.convolve(binary_skel, kernel, mode='constant')
        endpoints = (neighbor_count == 1) & (binary_skel == 1)

        # Iteratively remove short branches
        pruned = binary_skel.copy()
        pixels_removed = 0

        for _ in range(prune_length):
            # Find current endpoints
            neighbor_count = ndimage.convolve(pruned, kernel, mode='constant')
            current_endpoints = (neighbor_count == 1) & (pruned == 1)

            if not np.any(current_endpoints):
                break

            # Remove endpoints
            pruned[current_endpoints] = 0
            pixels_removed += np.sum(current_endpoints)

        # Convert back to uint8
        pruned = (pruned * 255).astype(np.uint8)

        logger.info(f"Pruned {pixels_removed} pixels from skeleton branches")

        return pruned, pixels_removed

    def clean_skeleton(self, skeleton: np.ndarray) -> np.ndarray:
        """
        Clean skeleton by removing isolated pixels and small components.

        Args:
            skeleton: Binary skeleton image

        Returns:
            Cleaned skeleton
        """
        # Convert to binary
        binary_skel = (skeleton > 0)

        # Remove small objects
        cleaned = remove_small_objects(binary_skel, min_size=10, connectivity=2)

        # Convert back to uint8
        cleaned = (cleaned * 255).astype(np.uint8)

        logger.debug("Cleaned skeleton")

        return cleaned

    def process(self, mask: np.ndarray) -> Tuple[np.ndarray, dict]:
        """
        Apply full skeletonization pipeline.

        Args:
            mask: Binary road mask

        Returns:
            Tuple of (skeleton, processing_stats)
        """
        logger.info("Starting skeletonization pipeline")

        # Skeletonize
        skeleton = self.skeletonize_mask(mask)

        # Clean skeleton
        skeleton = self.clean_skeleton(skeleton)

        # Prune branches if enabled
        pixels_removed = 0
        if self.config.apply_pruning:
            skeleton, pixels_removed = self.prune_branches(skeleton)

        # Calculate statistics
        skeleton_pixels = np.sum(skeleton > 0)
        mask_pixels = np.sum(mask > 0)

        stats = {
            "skeleton_pixels": int(skeleton_pixels),
            "original_mask_pixels": int(mask_pixels),
            "pixels_pruned": int(pixels_removed),
            "compression_ratio": float(skeleton_pixels / mask_pixels) if mask_pixels > 0 else 0.0,
            "method": self.config.method,
        }

        logger.info(f"Skeletonization completed: {stats}")

        return skeleton, stats

    def get_config(self) -> dict:
        """
        Get skeletonization configuration.

        Returns:
            Configuration dictionary
        """
        return {
            "method": self.config.method,
            "prune_length": self.config.prune_length,
            "apply_pruning": self.config.apply_pruning,
        }
