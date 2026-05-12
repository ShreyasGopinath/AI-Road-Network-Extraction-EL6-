"""
Example usage scenarios for the modular API.
"""

import requests
import time
from pathlib import Path


def example_1_basic_workflow():
    """Example 1: Basic workflow - Load model and predict."""
    print("\n" + "="*60)
    print("Example 1: Basic Workflow")
    print("="*60)

    base_url = "http://localhost:8000/api/v1"

    # Step 1: Check health
    print("\n1. Checking API health...")
    response = requests.get(f"{base_url}/health")
    print(f"   Status: {response.json()['status']}")

    # Step 2: Load model
    print("\n2. Loading model...")
    response = requests.post(f"{base_url}/model/load")
    if response.json().get("success"):
        print("   ✓ Model loaded successfully")
    else:
        print("   ⚠ Model not available (add checkpoint to checkpoints/)")
        return

    # Step 3: Predict (example - requires actual image)
    print("\n3. Ready to predict!")
    print("   Use: POST /api/v1/predict with image file")


def example_2_full_pipeline():
    """Example 2: Complete pipeline with all steps."""
    print("\n" + "="*60)
    print("Example 2: Full Pipeline")
    print("="*60)

    base_url = "http://localhost:8000/api/v1"

    # This example shows the complete workflow
    # Uncomment and add your image path to run

    # image_path = "your_satellite_image.jpg"
    #
    # # 1. Predict
    # with open(image_path, "rb") as f:
    #     response = requests.post(
    #         f"{base_url}/predict",
    #         files={"file": f},
    #         params={"apply_postprocessing": True}
    #     )
    # print(f"Segmentation: {response.json()['results']['road_pixels']} road pixels")
    #
    # # 2. Extract graph
    # response = requests.post(f"{base_url}/graph")
    # graph = response.json()
    # print(f"Graph: {graph['results']['num_nodes']} nodes, {graph['results']['num_edges']} edges")
    #
    # # 3. Compute analytics
    # response = requests.post(f"{base_url}/analytics")
    # analytics = response.json()
    # print(f"Road density: {analytics['results']['density_metrics']['road_density']:.6f}")
    #
    # # 4. Find shortest path (if nodes exist)
    # if graph['results']['num_nodes'] >= 2:
    #     response = requests.post(
    #         f"{base_url}/shortest-path",
    #         json={"source_node": 0, "target_node": 1}
    #     )
    #     path = response.json()
    #     if path['success']:
    #         print(f"Shortest path: {len(path['path'])} nodes, length: {path['path_length']:.2f}")

    print("\n   Uncomment code and add image path to run full pipeline")


def example_3_monitoring():
    """Example 3: Monitoring and health checks."""
    print("\n" + "="*60)
    print("Example 3: Monitoring")
    print("="*60)

    base_url = "http://localhost:8000/api/v1"

    # Basic health
    print("\n1. Basic Health Check")
    response = requests.get(f"{base_url}/health")
    data = response.json()
    print(f"   Status: {data['status']}")
    print(f"   Model loaded: {data['model_loaded']}")

    # Detailed health
    print("\n2. Detailed Health Check")
    response = requests.get(f"{base_url}/health/detailed")
    data = response.json()
    print(f"   CPU: {data['system']['cpu_percent']}%")
    print(f"   Memory: {data['system']['memory']['percent']}%")
    print(f"   GPU Available: {data['gpu']['available']}")

    # Readiness
    print("\n3. Readiness Probe")
    response = requests.get(f"{base_url}/health/ready")
    data = response.json()
    print(f"   Ready: {data.get('ready', False)}")

    # Liveness
    print("\n4. Liveness Probe")
    response = requests.get(f"{base_url}/health/live")
    data = response.json()
    print(f"   Alive: {data['alive']}")


def example_4_error_handling():
    """Example 4: Error handling demonstration."""
    print("\n" + "="*60)
    print("Example 4: Error Handling")
    print("="*60)

    base_url = "http://localhost:8000/api/v1"

    # Test 1: Invalid endpoint
    print("\n1. Invalid Endpoint (404)")
    response = requests.get(f"{base_url}/invalid")
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")

    # Test 2: Predict without model
    print("\n2. Predict Without Model (503)")
    try:
        import io
        from PIL import Image
        import numpy as np

        # Create dummy image
        img = Image.fromarray(np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8))
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='PNG')
        img_bytes.seek(0)

        response = requests.post(
            f"{base_url}/predict",
            files={"file": ("test.png", img_bytes, "image/png")}
        )
        print(f"   Status: {response.status_code}")
        if response.status_code != 200:
            print(f"   Error: {response.json().get('error', 'Unknown')}")
    except Exception as e:
        print(f"   Error: {e}")

    # Test 3: Invalid file type
    print("\n3. Invalid File Type (400)")
    try:
        response = requests.post(
            f"{base_url}/predict",
            files={"file": ("test.txt", b"not an image", "text/plain")}
        )
        print(f"   Status: {response.status_code}")
        if response.status_code != 200:
            print(f"   Error: {response.json().get('error', 'Unknown')}")
    except Exception as e:
        print(f"   Error: {e}")


def example_5_request_tracking():
    """Example 5: Request tracking with headers."""
    print("\n" + "="*60)
    print("Example 5: Request Tracking")
    print("="*60)

    base_url = "http://localhost:8000/api/v1"

    print("\n1. Making request and checking headers...")
    response = requests.get(f"{base_url}/health")

    # Check custom headers
    if "X-Request-ID" in response.headers:
        print(f"   Request ID: {response.headers['X-Request-ID']}")
    else:
        print("   ⚠ Request ID header not found")

    if "X-Process-Time" in response.headers:
        print(f"   Process Time: {response.headers['X-Process-Time']}")
    else:
        print("   ⚠ Process time header not found")

    # Make multiple requests and track
    print("\n2. Making 5 requests and tracking performance...")
    times = []
    for i in range(5):
        start = time.time()
        response = requests.get(f"{base_url}/health")
        elapsed = time.time() - start
        times.append(elapsed)
        print(f"   Request {i+1}: {elapsed*1000:.2f}ms")

    print(f"\n   Average: {sum(times)/len(times)*1000:.2f}ms")
    print(f"   Min: {min(times)*1000:.2f}ms")
    print(f"   Max: {max(times)*1000:.2f}ms")


def example_6_model_management():
    """Example 6: Model management operations."""
    print("\n" + "="*60)
    print("Example 6: Model Management")
    print("="*60)

    base_url = "http://localhost:8000/api/v1"

    # List checkpoints
    print("\n1. Listing Available Checkpoints")
    response = requests.get(f"{base_url}/model/checkpoints")
    data = response.json()
    print(f"   Found {data['num_checkpoints']} checkpoint(s)")
    for ckpt in data['checkpoints']:
        print(f"   - {ckpt['name']} ({ckpt['size_mb']:.2f} MB)")

    # Get model info
    print("\n2. Model Information")
    response = requests.get(f"{base_url}/model/info")
    data = response.json()
    print(f"   Status: {data['status']}")
    if data['status'] == 'loaded':
        print(f"   Architecture: {data['architecture']}")
        print(f"   Encoder: {data['encoder']}")
        print(f"   Parameters: {data['total_parameters']:,}")


def main():
    """Run all examples."""
    print("\n" + "="*60)
    print("Road Network Extraction API - Usage Examples")
    print("="*60)

    # Check if server is running
    try:
        requests.get("http://localhost:8000", timeout=2)
    except requests.exceptions.ConnectionError:
        print("\n✗ ERROR: Cannot connect to API server")
        print("Make sure the server is running: python main.py")
        return

    # Run examples
    example_1_basic_workflow()
    example_2_full_pipeline()
    example_3_monitoring()
    example_4_error_handling()
    example_5_request_tracking()
    example_6_model_management()

    print("\n" + "="*60)
    print("Examples completed!")
    print("="*60)
    print("\nFor more information:")
    print("- API Documentation: http://localhost:8000/docs")
    print("- Complete docs: API_DOCUMENTATION.md")
    print("- Python client: client_modular.py")


if __name__ == "__main__":
    main()
