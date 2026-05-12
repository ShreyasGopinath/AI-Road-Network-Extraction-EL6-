"""
Visualization utilities for road network extraction results.
"""

import numpy as np
import cv2
import matplotlib.pyplot as plt
from typing import Optional, Tuple
import networkx as nx

from .logger import get_logger

logger = get_logger(__name__)


def visualize_segmentation(
    original_image: np.ndarray,
    segmentation_mask: np.ndarray,
    alpha: float = 0.5
) -> np.ndarray:
    """
    Overlay segmentation mask on original image.

    Args:
        original_image: Original RGB image
        segmentation_mask: Binary segmentation mask
        alpha: Transparency factor for overlay

    Returns:
        Visualization image
    """
    # Ensure mask is binary
    mask = (segmentation_mask > 0).astype(np.uint8) * 255

    # Resize mask to match original image dimensions if needed
    if mask.shape[:2] != original_image.shape[:2]:
        mask = cv2.resize(mask, (original_image.shape[1], original_image.shape[0]),
                         interpolation=cv2.INTER_NEAREST)

    # Create colored mask (red for roads)
    colored_mask = np.zeros_like(original_image)
    colored_mask[:, :, 0] = mask  # Red channel

    # Blend with original image
    visualization = cv2.addWeighted(original_image, 1 - alpha, colored_mask, alpha, 0)

    return visualization


def visualize_skeleton(
    original_image: np.ndarray,
    skeleton: np.ndarray,
    color: Tuple[int, int, int] = (0, 255, 0)
) -> np.ndarray:
    """
    Overlay skeleton on original image.

    Args:
        original_image: Original RGB image
        skeleton: Binary skeleton image
        color: Color for skeleton (BGR format)

    Returns:
        Visualization image
    """
    visualization = original_image.copy()

    # Find skeleton pixels
    skeleton_pixels = np.where(skeleton > 0)

    # Draw skeleton
    visualization[skeleton_pixels[0], skeleton_pixels[1]] = color

    return visualization


def visualize_graph(
    original_image: np.ndarray,
    graph: nx.Graph,
    node_color: Tuple[int, int, int] = (255, 0, 0),
    edge_color: Tuple[int, int, int] = (0, 255, 0),
    node_radius: int = 3,
    edge_thickness: int = 2,
    skeleton_shape: Optional[Tuple[int, int]] = None
) -> np.ndarray:
    """
    Visualize road network graph on original image.

    Args:
        original_image: Original RGB image
        graph: NetworkX graph with node positions
        node_color: Color for nodes (BGR format)
        edge_color: Color for edges (BGR format)
        node_radius: Radius of node circles
        edge_thickness: Thickness of edge lines
        skeleton_shape: Shape of skeleton (H, W) for coordinate scaling

    Returns:
        Visualization image
    """
    visualization = original_image.copy()

    # Calculate scaling factors if skeleton shape is provided
    scale_y = 1.0
    scale_x = 1.0
    if skeleton_shape is not None:
        scale_y = original_image.shape[0] / skeleton_shape[0]
        scale_x = original_image.shape[1] / skeleton_shape[1]

    # Draw edges
    for u, v in graph.edges():
        if 'pos' in graph.nodes[u] and 'pos' in graph.nodes[v]:
            pos_u = graph.nodes[u]['pos']
            pos_v = graph.nodes[v]['pos']

            # Scale coordinates to match original image size
            pt1 = (int(pos_u[1] * scale_x), int(pos_u[0] * scale_y))  # (x, y)
            pt2 = (int(pos_v[1] * scale_x), int(pos_v[0] * scale_y))

            cv2.line(visualization, pt1, pt2, edge_color, edge_thickness)

    # Draw nodes
    for node in graph.nodes():
        if 'pos' in graph.nodes[node]:
            pos = graph.nodes[node]['pos']
            # Scale coordinates to match original image size
            center = (int(pos[1] * scale_x), int(pos[0] * scale_y))  # (x, y)
            cv2.circle(visualization, center, node_radius, node_color, -1)

    return visualization

    return visualization


def create_comparison_plot(
    original_image: np.ndarray,
    segmentation: np.ndarray,
    skeleton: np.ndarray,
    graph_visualization: np.ndarray,
    save_path: Optional[str] = None
) -> np.ndarray:
    """
    Create a comparison plot showing all stages of processing.

    Args:
        original_image: Original input image
        segmentation: Segmentation result
        skeleton: Skeleton result
        graph_visualization: Graph visualization
        save_path: Optional path to save the plot

    Returns:
        Combined visualization image
    """
    fig, axes = plt.subplots(2, 2, figsize=(12, 12))

    # Original image
    axes[0, 0].imshow(original_image)
    axes[0, 0].set_title("Original Image")
    axes[0, 0].axis("off")

    # Segmentation
    axes[0, 1].imshow(segmentation, cmap="gray")
    axes[0, 1].set_title("Segmentation")
    axes[0, 1].axis("off")

    # Skeleton
    axes[1, 0].imshow(skeleton, cmap="gray")
    axes[1, 0].set_title("Skeleton")
    axes[1, 0].axis("off")

    # Graph
    axes[1, 1].imshow(graph_visualization)
    axes[1, 1].set_title("Road Network Graph")
    axes[1, 1].axis("off")

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
        logger.info(f"Saved comparison plot to: {save_path}")

    # Convert plot to image
    fig.canvas.draw()
    plot_image = np.frombuffer(fig.canvas.tostring_rgb(), dtype=np.uint8)
    plot_image = plot_image.reshape(fig.canvas.get_width_height()[::-1] + (3,))

    plt.close(fig)

    return plot_image
