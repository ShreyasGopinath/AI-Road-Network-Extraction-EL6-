"""
Image processing utilities.
"""

import numpy as np
import cv2
from pathlib import Path
from typing import Union, Tuple, Optional
from PIL import Image

from .logger import get_logger

logger = get_logger(__name__)


def load_image(
    image_path: Union[str, Path],
    target_size: Optional[Tuple[int, int]] = None,
    color_mode: str = "RGB"
) -> np.ndarray:
    """
    Load an image from file.

    Args:
        image_path: Path to the image file
        target_size: Optional target size (width, height) for resizing
        color_mode: Color mode - 'RGB', 'BGR', or 'GRAY'

    Returns:
        Image as numpy array

    Raises:
        FileNotFoundError: If image file doesn't exist
        ValueError: If image cannot be loaded
    """
    image_path = Path(image_path)

    if not image_path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    try:
        # Load with PIL for better format support
        image = Image.open(image_path)

        # Convert to RGB if needed
        if color_mode == "RGB":
            image = image.convert("RGB")
        elif color_mode == "GRAY":
            image = image.convert("L")

        # Convert to numpy array
        image_array = np.array(image)

        # Resize if needed
        if target_size:
            image_array = cv2.resize(image_array, target_size, interpolation=cv2.INTER_LINEAR)

        # Convert RGB to BGR if needed
        if color_mode == "BGR" and len(image_array.shape) == 3:
            image_array = cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)

        logger.info(f"Loaded image: {image_path} with shape {image_array.shape}")
        return image_array

    except Exception as e:
        raise ValueError(f"Failed to load image {image_path}: {str(e)}")


def save_image(
    image: np.ndarray,
    output_path: Union[str, Path],
    color_mode: str = "RGB"
) -> None:
    """
    Save an image to file.

    Args:
        image: Image as numpy array
        output_path: Path to save the image
        color_mode: Color mode of input - 'RGB', 'BGR', or 'GRAY'

    Raises:
        ValueError: If image cannot be saved
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        # Convert BGR to RGB if needed
        if color_mode == "BGR" and len(image.shape) == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        # Convert to PIL Image and save
        pil_image = Image.fromarray(image)
        pil_image.save(output_path)

        logger.info(f"Saved image to: {output_path}")

    except Exception as e:
        raise ValueError(f"Failed to save image to {output_path}: {str(e)}")


def normalize_image(
    image: np.ndarray,
    mean: Tuple[float, float, float] = (0.485, 0.456, 0.406),
    std: Tuple[float, float, float] = (0.229, 0.224, 0.225)
) -> np.ndarray:
    """
    Normalize image using mean and std (ImageNet normalization).

    Args:
        image: Image as numpy array (H, W, C) with values in [0, 255]
        mean: Mean values for each channel
        std: Standard deviation values for each channel

    Returns:
        Normalized image as float32 array
    """
    # Convert to float and scale to [0, 1]
    image = image.astype(np.float32) / 255.0

    # Normalize
    mean_array = np.array(mean, dtype=np.float32).reshape(1, 1, 3)
    std_array = np.array(std, dtype=np.float32).reshape(1, 1, 3)

    normalized = (image - mean_array) / std_array

    return normalized


def denormalize_image(
    image: np.ndarray,
    mean: Tuple[float, float, float] = (0.485, 0.456, 0.406),
    std: Tuple[float, float, float] = (0.229, 0.224, 0.225)
) -> np.ndarray:
    """
    Denormalize image back to [0, 255] range.

    Args:
        image: Normalized image as numpy array
        mean: Mean values used for normalization
        std: Standard deviation values used for normalization

    Returns:
        Denormalized image as uint8 array
    """
    mean_array = np.array(mean, dtype=np.float32).reshape(1, 1, 3)
    std_array = np.array(std, dtype=np.float32).reshape(1, 1, 3)

    # Denormalize
    denormalized = (image * std_array) + mean_array

    # Scale to [0, 255] and convert to uint8
    denormalized = np.clip(denormalized * 255.0, 0, 255).astype(np.uint8)

    return denormalized


def resize_with_aspect_ratio(
    image: np.ndarray,
    target_size: Tuple[int, int],
    pad_value: int = 0
) -> Tuple[np.ndarray, Tuple[int, int, int, int]]:
    """
    Resize image while maintaining aspect ratio with padding.

    Args:
        image: Input image
        target_size: Target size (width, height)
        pad_value: Value to use for padding

    Returns:
        Tuple of (resized_image, padding_info)
        padding_info: (top, bottom, left, right)
    """
    h, w = image.shape[:2]
    target_w, target_h = target_size

    # Calculate scaling factor
    scale = min(target_w / w, target_h / h)

    # Calculate new dimensions
    new_w = int(w * scale)
    new_h = int(h * scale)

    # Resize
    resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_LINEAR)

    # Calculate padding
    pad_w = target_w - new_w
    pad_h = target_h - new_h

    top = pad_h // 2
    bottom = pad_h - top
    left = pad_w // 2
    right = pad_w - left

    # Add padding
    if len(image.shape) == 3:
        padded = cv2.copyMakeBorder(
            resized, top, bottom, left, right,
            cv2.BORDER_CONSTANT, value=[pad_value] * 3
        )
    else:
        padded = cv2.copyMakeBorder(
            resized, top, bottom, left, right,
            cv2.BORDER_CONSTANT, value=pad_value
        )

    return padded, (top, bottom, left, right)
