"""Inference module for road segmentation."""

from .model_loader import ModelLoader
from .predictor import RoadSegmentationPredictor

__all__ = ["ModelLoader", "RoadSegmentationPredictor"]
