"""
Example client script for the Road Network Extraction API.
"""

import requests
import json
from pathlib import Path
from typing import Optional


class RoadExtractionClient:
    """Client for interacting with the Road Network Extraction API."""

    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        Initialize client.

        Args:
            base_url: Base URL of the API
        """
        self.base_url = base_url
        self.api_url = f"{base_url}/api/v1"

    def health_check(self) -> dict:
        """Check API health."""
        response = requests.get(f"{self.api_url}/health")
        response.raise_for_status()
        return response.json()

    def load_model(self, checkpoint_path: Optional[str] = None) -> dict:
        """
        Load the segmentation model.

        Args:
            checkpoint_path: Optional path to model checkpoint

        Returns:
            Response dictionary
        """
        params = {}
        if checkpoint_path:
            params["checkpoint_path"] = checkpoint_path

        response = requests.post(f"{self.api_url}/model/load", params=params)
        response.raise_for_status()
        return response.json()

    def get_model_info(self) -> dict:
        """Get information about the loaded model."""
        response = requests.get(f"{self.api_url}/model/info")
        response.raise_for_status()
        return response.json()

    def predict(
        self,
        image_path: str,
        return_visualization: bool = True,
        return_probability: bool = False,
        apply_postprocessing: bool = True,
        extract_graph: bool = True,
        compute_analytics: bool = True,
    ) -> dict:
        """
        Perform road network extraction on an image.

        Args:
            image_path: Path to input image
            return_visualization: Return visualization images
            return_probability: Return probability map
            apply_postprocessing: Apply post-processing
            extract_graph: Extract road network graph
            compute_analytics: Compute analytics metrics

        Returns:
            Prediction results
        """
        with open(image_path, "rb") as f:
            files = {"file": f}
            params = {
                "return_visualization": return_visualization,
                "return_probability": return_probability,
                "apply_postprocessing": apply_postprocessing,
                "extract_graph": extract_graph,
                "compute_analytics": compute_analytics,
            }

            response = requests.post(
                f"{self.api_url}/predict",
                files=files,
                params=params,
            )
            response.raise_for_status()
            return response.json()

    def find_shortest_path(self, source_node: int, target_node: int) -> dict:
        """
        Find shortest path between two nodes.

        Args:
            source_node: Source node ID
            target_node: Target node ID

        Returns:
            Shortest path information
        """
        data = {
            "source_node": source_node,
            "target_node": target_node,
        }

        response = requests.post(
            f"{self.api_url}/graph/shortest-path",
            json=data,
        )
        response.raise_for_status()
        return response.json()

    def get_config(self) -> dict:
        """Get current API configuration."""
        response = requests.get(f"{self.api_url}/config")
        response.raise_for_status()
        return response.json()


def main():
    """Example usage of the client."""
    # Initialize client
    client = RoadExtractionClient("http://localhost:8000")

    print("=" * 60)
    print("Road Network Extraction API - Client Example")
    print("=" * 60)

    # 1. Health check
    print("\n1. Checking API health...")
    try:
        health = client.health_check()
        print(f"   Status: {health['status']}")
        print(f"   Version: {health['version']}")
        print(f"   Model loaded: {health['model_loaded']}")
    except Exception as e:
        print(f"   Error: {e}")
        return

    # 2. Load model
    print("\n2. Loading model...")
    try:
        result = client.load_model()
        if result["success"]:
            print("   ✓ Model loaded successfully")
            print(f"   Architecture: {result['model_info']['architecture']}")
            print(f"   Encoder: {result['model_info']['encoder']}")
        else:
            print(f"   ✗ Failed to load model: {result.get('message')}")
    except Exception as e:
        print(f"   Error: {e}")

    # 3. Get model info
    print("\n3. Getting model information...")
    try:
        info = client.get_model_info()
        print(f"   Status: {info['status']}")
        if info['status'] == 'loaded':
            print(f"   Total parameters: {info['total_parameters']:,}")
            print(f"   Trainable parameters: {info['trainable_parameters']:,}")
    except Exception as e:
        print(f"   Error: {e}")

    # 4. Predict (example - you need to provide an actual image path)
    print("\n4. Running prediction...")
    print("   Note: Update 'image_path' with your actual image file")

    # Uncomment and update with your image path:
    # image_path = "path/to/your/satellite_image.jpg"
    # try:
    #     result = client.predict(
    #         image_path=image_path,
    #         return_visualization=True,
    #         extract_graph=True,
    #         compute_analytics=True,
    #     )
    #
    #     if result["success"]:
    #         print("   ✓ Prediction successful")
    #
    #         # Graph statistics
    #         graph = result["results"]["graph"]
    #         print(f"   Nodes: {graph['num_nodes']}")
    #         print(f"   Edges: {graph['num_edges']}")
    #
    #         # Analytics
    #         analytics = result["results"]["analytics"]
    #         basic = analytics["basic_metrics"]
    #         print(f"   Connected components: {basic['num_connected_components']}")
    #         print(f"   Average degree: {basic['average_degree']:.2f}")
    #
    #         # Density metrics
    #         if "density_metrics" in analytics:
    #             density = analytics["density_metrics"]
    #             print(f"   Total road length: {density['total_road_length_pixels']} pixels")
    #             print(f"   Road density: {density['road_density']:.6f}")
    #     else:
    #         print(f"   ✗ Prediction failed: {result.get('error')}")
    # except Exception as e:
    #     print(f"   Error: {e}")

    # 5. Get configuration
    print("\n5. Getting configuration...")
    try:
        config = client.get_config()
        print(f"   Model architecture: {config['model']['architecture']}")
        print(f"   Encoder: {config['model']['encoder_name']}")
        print(f"   Image size: {config['inference']['image_size']}")
        print(f"   Threshold: {config['inference']['threshold']}")
    except Exception as e:
        print(f"   Error: {e}")

    print("\n" + "=" * 60)
    print("Example completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()
