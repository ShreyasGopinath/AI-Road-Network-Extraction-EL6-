"""
Pydantic models for API request/response schemas.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    model_loaded: bool


class PredictionRequest(BaseModel):
    """Request model for prediction endpoint."""
    return_visualization: bool = Field(default=True, description="Return visualization images")
    return_probability: bool = Field(default=False, description="Return probability map")
    apply_postprocessing: bool = Field(default=True, description="Apply post-processing")
    extract_graph: bool = Field(default=True, description="Extract road network graph")
    compute_analytics: bool = Field(default=True, description="Compute analytics metrics")


class PredictionResponse(BaseModel):
    """Response model for prediction endpoint."""
    success: bool
    message: str
    results: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class GraphNode(BaseModel):
    """Graph node information."""
    id: int
    position: List[float]
    type: str
    degree: int


class GraphEdge(BaseModel):
    """Graph edge information."""
    source: int
    target: int
    length: float


class GraphResponse(BaseModel):
    """Graph structure response."""
    success: bool
    message: str
    results: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class AnalyticsResponse(BaseModel):
    """Analytics metrics response."""
    success: bool
    message: str
    results: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class ShortestPathRequest(BaseModel):
    """Request for shortest path computation."""
    source_node: int = Field(..., description="Source node ID")
    target_node: int = Field(..., description="Target node ID")


class ShortestPathResponse(BaseModel):
    """Shortest path response."""
    success: bool
    path: Optional[List[int]] = None
    path_length: Optional[float] = None
    num_nodes: Optional[int] = None
    coordinates: Optional[List[List[float]]] = None
    error: Optional[str] = None


class ModelInfoResponse(BaseModel):
    """Model information response."""
    status: str
    architecture: Optional[str] = None
    encoder: Optional[str] = None
    attention_type: Optional[str] = None
    total_parameters: Optional[int] = None
    trainable_parameters: Optional[int] = None
    input_channels: Optional[int] = None
    output_classes: Optional[int] = None
