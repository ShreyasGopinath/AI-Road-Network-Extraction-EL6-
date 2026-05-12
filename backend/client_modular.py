"""
Updated Python client for the modular API.
"""

import requests
from pathlib import Path
from typing import Optional


class RoadExtractionClient:
    """Client for the modular Road Network Extraction API."""

    def __init__(self, base_url: str = "http://localhost:8000"):
        """Initialize client."""
        self.base_url = base_url
        self.api_url = f"{base_url}/api/v1"

    # Health endpoints
    def health_check(self) -> dict:
        """Basic health check."""
        response = requests.get(f"{self.api_url}/health")
        response.raise_for_status()
        return response.json()

    def detailed_health(self) -> dict:
        """Detailed health check with system metrics."""
        response = requests.get(f"{self.api_url}/health/detailed")
        response.raise_for_status()
        return response.json()

    # Model endpoints
    def load_model(self, checkpoint_path: Optional[str] = None) -> dict:
        """Load segmentation model."""
        params = {}
        if checkpoint_path:
            params["checkpoint_path"] = checkpoint_path

        response = requests.post(f"{self.api_url}/model/load", params=params)
        response.raise_for_status()
        return response.json()

    def get_model_info(self) -> dict:
        """Get model information."""
        response = requests.get(f"{self.api_url}/model/info")
        response.raise_for_status()
        return response.json()

    def list_checkpoints(self) -> dict:
        """List available checkpoints."""
        response = requests.get(f"{self.api_url}/model/checkpoints")
        response.raise_for_status()
        return response.json()

    # Prediction endpoint
    def predict(
        self,
        image_path: str,
        return_visualization: bool = True,
        return_probability: bool = False,
        apply_postprocessing: bool = True,
        save_output: bool = False,
    ) -> dict:
        """Perform road segmentation."""
        with open(image_path, "rb") as f:
            files = {"file": f}
            params = {
                "return_visualization": return_visualization,
                "return_probability": return_probability,
                "apply_postprocessing": apply_postprocessing,
                "save_output": save_output,
            }

            response = requests.post(
                f"{self.api_url}/predict",
                files=files,
                params=params,
            )
            response.raise_for_status()
            return response.json()

    # Graph endpoint
    def extract_graph(self, return_visualization: bool = True) -> dict:
        """Extract road network graph."""
        params = {"return_visualization": return_visualization}
        response = requests.post(f"{self.api_url}/graph", params=params)
        response.raise_for_status()
        return response.json()

    # Analytics endpoint
    def compute_analytics(self) -> dict:
        """Compute road network analytics."""
        response = requests.post(f"{self.api_url}/analytics")
        response.raise_for_status()
        return response.json()

    def get_available_metrics(self) -> dict:
        """Get list of available metrics."""
        response = requests.get(f"{self.api_url}/analytics/metrics")
        response.raise_for_status()
        return response.json()

    # Shortest path endpoints
    def find_shortest_path(self, source_node: int, target_node: int) -> dict:
        """Find shortest path between nodes."""
        data = {
            "source_node": source_node,
            "target_node": target_node,
        }
        response = requests.post(f"{self.api_url}/shortest-path", json=data)
        response.raise_for_status()
        return response.json()

    def get_available_nodes(self) -> dict:
        """Get list of available nodes."""
        response = requests.get(f"{self.api_url}/shortest-path/nodes")
        response.raise_for_status()
        return response.json()

    # Complete workflow
    def full_pipeline(self, image_path: str) -> dict:
        """
        Run complete pipeline: predict -> graph -> analytics.

        Args:
            image_path: Path to satellite image

        Returns:
            Combined results from all steps
        """
        results = {}

        # Step 1: Predict
        print("Step 1: Running segmentation...")
        results["segmentation"] = self.predict(image_path)

        # Step 2: Extract graph
        print("Step 2: Extracting graph...")
        results["graph"] = self.extract_graph()

        # Step 3: Compute analytics
        print("Step 3: Computing analytics...")
        results["analytics"] = self.compute_analytics()

        return results


def main():
    """Example usage."""
    client = RoadExtractionClient("http://localhost:8000")

    print("=" * 60)
    print("Road Network Extraction API - Modular Client")
    print("=" * 60)

    # Health check
    print("\n1. Health Check")
    try:
        health = client.health_check()
        print(f"   Status: {health['status']}")
        print(f"   Model loaded: {health['model_loaded']}")
    except Exception as e:
        print(f"   Error: {e}")
        return

    # Load model
    print("\n2. Loading Model")
    try:
        result = client.load_model()
        if result["success"]:
            print("   ✓ Model loaded successfully")
        else:
            print(f"   ✗ Failed: {result.get('message')}")
    except Exception as e:
        print(f"   Error: {e}")

    # Example workflow (uncomment with actual image)
    # print("\n3. Running Full Pipeline")
    # try:
    #     results = client.full_pipeline("satellite_image.jpg")
    #
    #     # Segmentation results
    #     seg = results["segmentation"]["results"]
    #     print(f"   Segmentation: {seg['road_pixels']} road pixels")
    #
    #     # Graph results
    #     graph = results["graph"]["results"]
    #     print(f"   Graph: {graph['num_nodes']} nodes, {graph['num_edges']} edges")
    #
    #     # Analytics results
    #     analytics = results["analytics"]["results"]
    #     print(f"   Analytics: {len(analytics)} metric categories")
    #
    # except Exception as e:
    #     print(f"   Error: {e}")

    print("\n" + "=" * 60)
    print("Example completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()
