"""
Configuration management for the road network extraction system.
"""

from pathlib import Path
from typing import Optional
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings


class ModelConfig(BaseModel):
    """Model configuration parameters."""

    architecture: str = Field(default="Unet", description="Model architecture")
    encoder_name: str = Field(default="resnet34", description="Encoder backbone")
    encoder_weights: str = Field(default="imagenet", description="Encoder pretrained weights")
    in_channels: int = Field(default=3, description="Number of input channels")
    classes: int = Field(default=1, description="Number of output classes")
    activation: Optional[str] = Field(default=None, description="Activation function")
    attention_type: str = Field(default="scse", description="Attention mechanism type")


class InferenceConfig(BaseModel):
    """Inference configuration parameters."""

    device: str = Field(default="cpu", description="Device for inference (cuda/cpu)")
    batch_size: int = Field(default=1, description="Batch size for inference")
    image_size: tuple[int, int] = Field(default=(512, 512), description="Input image size")
    threshold: float = Field(default=0.5, description="Binary threshold for segmentation")
    normalize_mean: tuple[float, float, float] = Field(
        default=(0.485, 0.456, 0.406),
        description="ImageNet normalization mean"
    )
    normalize_std: tuple[float, float, float] = Field(
        default=(0.229, 0.224, 0.225),
        description="ImageNet normalization std"
    )


class PostProcessConfig(BaseModel):
    """Post-processing configuration parameters."""

    morphology_kernel_size: int = Field(default=2, description="Morphology kernel size")
    morphology_iterations: int = Field(default=1, description="Morphology iterations")
    min_area_threshold: int = Field(default=50, description="Minimum area to keep")
    apply_closing: bool = Field(default=True, description="Apply morphological closing")
    apply_opening: bool = Field(default=False, description="Apply morphological opening")


class SkeletonConfig(BaseModel):
    """Skeletonization configuration parameters."""

    method: str = Field(default="zhang", description="Skeletonization method (zhang/lee)")
    prune_length: int = Field(default=5, description="Length of branches to prune")
    apply_pruning: bool = Field(default=True, description="Apply branch pruning")


class GraphConfig(BaseModel):
    """Graph extraction configuration parameters."""

    node_distance_threshold: int = Field(default=10, description="Distance to merge nearby nodes")
    min_edge_length: int = Field(default=5, description="Minimum edge length to keep")
    simplify_graph: bool = Field(default=True, description="Simplify graph structure")


class AnalyticsConfig(BaseModel):
    """Analytics configuration parameters."""

    pixel_to_meter_ratio: float = Field(default=1.0, description="Pixel to meter conversion")
    compute_connectivity: bool = Field(default=True, description="Compute connectivity metrics")
    compute_density: bool = Field(default=True, description="Compute road density")
    compute_tortuosity: bool = Field(default=True, description="Compute path tortuosity")


class PathConfig(BaseModel):
    """Path configuration for directories."""

    checkpoint_dir: Path = Field(default=Path("backend/checkpoints"), description="Model checkpoint directory")
    output_dir: Path = Field(default=Path("backend/outputs"), description="Output directory")
    log_dir: Path = Field(default=Path("backend/logs"), description="Log directory")

    def create_directories(self) -> None:
        """Create all required directories if they don't exist."""
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)


class Settings(BaseSettings):
    """Main application settings."""

    app_name: str = Field(default="Road Network Extraction API", description="Application name")
    version: str = Field(default="1.0.0", description="API version")
    debug: bool = Field(default=False, description="Debug mode")

    model: ModelConfig = Field(default_factory=ModelConfig)
    inference: InferenceConfig = Field(default_factory=InferenceConfig)
    postprocess: PostProcessConfig = Field(default_factory=PostProcessConfig)
    skeleton: SkeletonConfig = Field(default_factory=SkeletonConfig)
    graph: GraphConfig = Field(default_factory=GraphConfig)
    analytics: AnalyticsConfig = Field(default_factory=AnalyticsConfig)
    paths: PathConfig = Field(default_factory=PathConfig)

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        env_nested_delimiter = "__"


def get_settings() -> Settings:
    """Get application settings singleton."""
    return Settings()
