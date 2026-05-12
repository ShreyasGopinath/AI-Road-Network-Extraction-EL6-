"""
Simple test script to verify the backend setup.
"""

import sys
from pathlib import Path

# Add parent directory to path so 'backend' can be imported as a module
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.config import get_settings
from backend.utils import setup_logger, get_logger


def test_imports():
    """Test that all modules can be imported."""
    print("Testing imports...")

    try:
        from backend.inference import ModelLoader, RoadSegmentationPredictor
        from backend.preprocessing import PostProcessor
        from backend.graph import Skeletonizer, GraphBuilder
        from backend.analytics import RoadAnalytics
        from backend.api import router
        print("✓ All imports successful")
        return True
    except Exception as e:
        print(f"✗ Import failed: {e}")
        return False


def test_configuration():
    """Test configuration loading."""
    print("\nTesting configuration...")

    try:
        settings = get_settings()
        print(f"✓ Configuration loaded")
        print(f"  - App name: {settings.app_name}")
        print(f"  - Version: {settings.version}")
        print(f"  - Model: {settings.model.architecture} with {settings.model.encoder_name}")
        print(f"  - Device: {settings.inference.device}")
        return True
    except Exception as e:
        print(f"✗ Configuration failed: {e}")
        return False


def test_directories():
    """Test directory creation."""
    print("\nTesting directory creation...")

    try:
        settings = get_settings()
        settings.paths.create_directories()

        dirs = [
            settings.paths.checkpoint_dir,
            settings.paths.output_dir,
            settings.paths.log_dir,
        ]

        for dir_path in dirs:
            if dir_path.exists():
                print(f"✓ Directory exists: {dir_path}")
            else:
                print(f"✗ Directory missing: {dir_path}")
                return False

        return True
    except Exception as e:
        print(f"✗ Directory creation failed: {e}")
        return False


def test_logger():
    """Test logging setup."""
    print("\nTesting logger...")

    try:
        logger = setup_logger("test_logger")
        logger.info("Test log message")
        print("✓ Logger working")
        return True
    except Exception as e:
        print(f"✗ Logger failed: {e}")
        return False


def test_model_loader():
    """Test model loader initialization."""
    print("\nTesting model loader...")

    try:
        from backend.inference import ModelLoader
        settings = get_settings()

        loader = ModelLoader(settings.model)
        print("✓ ModelLoader initialized")

        info = loader.get_model_info()
        print(f"  - Status: {info['status']}")
        return True
    except Exception as e:
        print(f"✗ ModelLoader failed: {e}")
        return False


def test_processors():
    """Test processor initialization."""
    print("\nTesting processors...")

    try:
        from backend.preprocessing import PostProcessor
        from backend.graph import Skeletonizer, GraphBuilder
        from backend.analytics import RoadAnalytics

        settings = get_settings()

        postprocessor = PostProcessor(settings.postprocess)
        print("✓ PostProcessor initialized")

        skeletonizer = Skeletonizer(settings.skeleton)
        print("✓ Skeletonizer initialized")

        graph_builder = GraphBuilder(settings.graph)
        print("✓ GraphBuilder initialized")

        analytics = RoadAnalytics(settings.analytics)
        print("✓ RoadAnalytics initialized")

        return True
    except Exception as e:
        print(f"✗ Processor initialization failed: {e}")
        return False


def test_api_app():
    """Test FastAPI app creation."""
    print("\nTesting FastAPI app...")

    try:
        from backend.main import app
        print("✓ FastAPI app created")
        print(f"  - Title: {app.title}")
        print(f"  - Version: {app.version}")
        return True
    except Exception as e:
        print(f"✗ FastAPI app failed: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("Road Network Extraction Backend - Setup Verification")
    print("=" * 60)

    tests = [
        test_imports,
        test_configuration,
        test_directories,
        test_logger,
        test_model_loader,
        test_processors,
        test_api_app,
    ]

    results = []
    for test in tests:
        results.append(test())

    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)

    passed = sum(results)
    total = len(results)

    print(f"Passed: {passed}/{total}")

    if passed == total:
        print("\n✓ All tests passed! Backend is ready to use.")
        print("\nNext steps:")
        print("1. Place your model checkpoint in backend/checkpoints/")
        print("2. Copy .env.example to .env and configure")
        print("3. Run: python main.py")
        print("4. Visit: http://localhost:8000/docs")
        return 0
    else:
        print(f"\n✗ {total - passed} test(s) failed. Please fix the issues above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
