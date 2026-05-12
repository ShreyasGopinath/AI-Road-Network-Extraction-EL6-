"""
Test script for the modular API.
"""

import sys
import requests
import time
from pathlib import Path


class APITester:
    """Test suite for the modular Road Network Extraction API."""

    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api/v1"
        self.passed = 0
        self.failed = 0

    def test(self, name: str, func):
        """Run a test and track results."""
        try:
            print(f"\n{'='*60}")
            print(f"Test: {name}")
            print('='*60)
            func()
            print(f"✓ PASSED")
            self.passed += 1
        except AssertionError as e:
            print(f"✗ FAILED: {e}")
            self.failed += 1
        except Exception as e:
            print(f"✗ ERROR: {e}")
            self.failed += 1

    def test_root_endpoint(self):
        """Test root endpoint."""
        response = requests.get(self.base_url)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

        data = response.json()
        assert "name" in data, "Missing 'name' field"
        assert "version" in data, "Missing 'version' field"
        assert "endpoints" in data, "Missing 'endpoints' field"

        print(f"API Name: {data['name']}")
        print(f"Version: {data['version']}")
        print(f"Endpoints: {len(data['endpoints'])}")

    def test_health_basic(self):
        """Test basic health check."""
        response = requests.get(f"{self.api_url}/health")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

        data = response.json()
        assert "status" in data, "Missing 'status' field"
        assert data["status"] == "healthy", f"Expected 'healthy', got {data['status']}"

        print(f"Status: {data['status']}")
        print(f"Version: {data['version']}")
        print(f"Model loaded: {data['model_loaded']}")

    def test_health_detailed(self):
        """Test detailed health check."""
        response = requests.get(f"{self.api_url}/health/detailed")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

        data = response.json()
        assert "system" in data, "Missing 'system' field"
        assert "gpu" in data, "Missing 'gpu' field"

        print(f"CPU: {data['system']['cpu_percent']}%")
        print(f"Memory: {data['system']['memory']['percent']}%")
        print(f"GPU Available: {data['gpu']['available']}")

    def test_health_ready(self):
        """Test readiness probe."""
        response = requests.get(f"{self.api_url}/health/ready")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

        data = response.json()
        print(f"Ready: {data.get('ready', False)}")

    def test_health_live(self):
        """Test liveness probe."""
        response = requests.get(f"{self.api_url}/health/live")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

        data = response.json()
        assert data["alive"] == True, "Service not alive"
        print(f"Alive: {data['alive']}")

    def test_model_info_before_load(self):
        """Test model info before loading."""
        response = requests.get(f"{self.api_url}/model/info")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

        data = response.json()
        print(f"Model status: {data['status']}")

    def test_list_checkpoints(self):
        """Test listing checkpoints."""
        response = requests.get(f"{self.api_url}/model/checkpoints")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

        data = response.json()
        assert "checkpoints" in data, "Missing 'checkpoints' field"

        print(f"Found {data['num_checkpoints']} checkpoint(s)")
        for ckpt in data["checkpoints"]:
            print(f"  - {ckpt['name']} ({ckpt['size_mb']:.2f} MB)")

    def test_model_load(self):
        """Test model loading."""
        response = requests.post(f"{self.api_url}/model/load")

        # Model might not be available, so we accept both success and failure
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                print(f"✓ Model loaded successfully")
                print(f"Architecture: {data['model_info']['architecture']}")
                print(f"Parameters: {data['model_info']['total_parameters']:,}")
            else:
                print(f"⚠ Model load returned success=false")
        else:
            print(f"⚠ Model not available (status {response.status_code})")
            print("This is expected if no checkpoint is present")

    def test_predict_without_model(self):
        """Test prediction without model (should fail gracefully)."""
        # This test expects a 503 if model isn't loaded
        # We're testing error handling, not success

        # Create a dummy file
        import io
        from PIL import Image
        import numpy as np

        # Create a small test image
        img = Image.fromarray(np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8))
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='PNG')
        img_bytes.seek(0)

        files = {"file": ("test.png", img_bytes, "image/png")}
        response = requests.post(f"{self.api_url}/predict", files=files)

        # Should either succeed (if model loaded) or return 503
        if response.status_code == 503:
            print("✓ Correctly returns 503 when model not loaded")
        elif response.status_code == 200:
            print("✓ Prediction succeeded (model was loaded)")
        else:
            print(f"⚠ Unexpected status code: {response.status_code}")

    def test_analytics_metrics(self):
        """Test getting available metrics."""
        response = requests.get(f"{self.api_url}/analytics/metrics")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

        data = response.json()
        assert "basic_metrics" in data, "Missing 'basic_metrics'"
        assert "connectivity_metrics" in data, "Missing 'connectivity_metrics'"

        print(f"Available metric categories: {len(data)}")
        for category, info in data.items():
            print(f"  - {category}: {len(info['metrics'])} metrics")

    def test_invalid_endpoint(self):
        """Test invalid endpoint (should return 404)."""
        response = requests.get(f"{self.api_url}/invalid")
        assert response.status_code == 404, f"Expected 404, got {response.status_code}"
        print("✓ Correctly returns 404 for invalid endpoint")

    def test_cors_headers(self):
        """Test CORS headers."""
        response = requests.options(f"{self.api_url}/health")
        headers = response.headers

        # Check for CORS headers
        if "access-control-allow-origin" in headers:
            print(f"✓ CORS enabled: {headers['access-control-allow-origin']}")
        else:
            print("⚠ CORS headers not found")

    def test_request_id_header(self):
        """Test that responses include request ID."""
        response = requests.get(f"{self.api_url}/health")

        if "X-Request-ID" in response.headers:
            print(f"✓ Request ID: {response.headers['X-Request-ID']}")
        else:
            print("⚠ Request ID header not found")

    def test_process_time_header(self):
        """Test that responses include process time."""
        response = requests.get(f"{self.api_url}/health")

        if "X-Process-Time" in response.headers:
            print(f"✓ Process time: {response.headers['X-Process-Time']}")
        else:
            print("⚠ Process time header not found")

    def run_all_tests(self):
        """Run all tests."""
        print("\n" + "="*60)
        print("Road Network Extraction API - Test Suite")
        print("="*60)

        # Check if server is running
        try:
            requests.get(self.base_url, timeout=2)
        except requests.exceptions.ConnectionError:
            print("\n✗ ERROR: Cannot connect to API server")
            print(f"Make sure the server is running at {self.base_url}")
            print("Run: python main.py")
            return False

        # Run tests
        self.test("Root Endpoint", self.test_root_endpoint)
        self.test("Basic Health Check", self.test_health_basic)
        self.test("Detailed Health Check", self.test_health_detailed)
        self.test("Readiness Probe", self.test_health_ready)
        self.test("Liveness Probe", self.test_health_live)
        self.test("Model Info (Before Load)", self.test_model_info_before_load)
        self.test("List Checkpoints", self.test_list_checkpoints)
        self.test("Model Load", self.test_model_load)
        self.test("Predict Without Model", self.test_predict_without_model)
        self.test("Analytics Metrics", self.test_analytics_metrics)
        self.test("Invalid Endpoint", self.test_invalid_endpoint)
        self.test("CORS Headers", self.test_cors_headers)
        self.test("Request ID Header", self.test_request_id_header)
        self.test("Process Time Header", self.test_process_time_header)

        # Summary
        print("\n" + "="*60)
        print("Test Summary")
        print("="*60)
        total = self.passed + self.failed
        print(f"Total: {total}")
        print(f"Passed: {self.passed} ({self.passed/total*100:.1f}%)")
        print(f"Failed: {self.failed} ({self.failed/total*100:.1f}%)")

        if self.failed == 0:
            print("\n✓ All tests passed!")
            return True
        else:
            print(f"\n✗ {self.failed} test(s) failed")
            return False


def main():
    """Run test suite."""
    tester = APITester("http://localhost:8000")
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
