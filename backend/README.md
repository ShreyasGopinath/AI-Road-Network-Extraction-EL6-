# Road Network Extraction API

Production-grade FastAPI backend for automatic road network extraction from satellite imagery using Attention U-Net.

## Features

- **Deep Learning Segmentation**: Attention U-Net with ResNet34 encoder and SCSE attention
- **Advanced Post-processing**: Morphological operations and component filtering
- **Skeletonization**: Zhang/Lee methods with branch pruning
- **Graph Extraction**: NetworkX-based road network graph construction
- **Comprehensive Analytics**: Connectivity, density, tortuosity, and centrality metrics
- **RESTful API**: FastAPI with automatic OpenAPI documentation
- **Production-Ready**: Type hints, logging, error handling, and configuration management

## Architecture

```
Input Image
    ↓
Segmentation (Attention U-Net)
    ↓
Post-processing (Morphology)
    ↓
Skeletonization (Zhang/Lee)
    ↓
Graph Extraction (NetworkX)
    ↓
Analytics & Metrics
    ↓
Structured Results + Visualizations
```

## Installation

### 1. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
cp .env.example .env
# Edit .env with your configuration
```

### 4. Add Model Checkpoint

Place your trained model checkpoint in `backend/checkpoints/`:

```bash
mkdir -p checkpoints
# Copy your model.pth file to checkpoints/
```

## Usage

### Start the Server

```bash
python main.py
```

Or with uvicorn:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### API Endpoints

#### 1. Health Check
```bash
GET /api/v1/health
```

#### 2. Load Model
```bash
POST /api/v1/model/load
```

#### 3. Get Model Info
```bash
GET /api/v1/model/info
```

#### 4. Predict (Main Pipeline)
```bash
POST /api/v1/predict
Content-Type: multipart/form-data

Parameters:
- file: Image file (required)
- return_visualization: bool (default: true)
- return_probability: bool (default: false)
- apply_postprocessing: bool (default: true)
- extract_graph: bool (default: true)
- compute_analytics: bool (default: true)
```

#### 5. Shortest Path
```bash
POST /api/v1/graph/shortest-path
Content-Type: application/json

{
  "source_node": 0,
  "target_node": 10
}
```

#### 6. Get Configuration
```bash
GET /api/v1/config
```

## Example Usage with Python

```python
import requests

# Load model
response = requests.post("http://localhost:8000/api/v1/model/load")
print(response.json())

# Predict
with open("satellite_image.jpg", "rb") as f:
    files = {"file": f}
    params = {
        "return_visualization": True,
        "extract_graph": True,
        "compute_analytics": True
    }
    response = requests.post(
        "http://localhost:8000/api/v1/predict",
        files=files,
        params=params
    )

results = response.json()
print(f"Nodes: {results['results']['graph']['num_nodes']}")
print(f"Edges: {results['results']['graph']['num_edges']}")
print(f"Analytics: {results['results']['analytics']}")
```

## Example Usage with cURL

```bash
# Load model
curl -X POST http://localhost:8000/api/v1/model/load

# Predict
curl -X POST http://localhost:8000/api/v1/predict \
  -F "file=@satellite_image.jpg" \
  -F "return_visualization=true" \
  -F "extract_graph=true"

# Shortest path
curl -X POST http://localhost:8000/api/v1/graph/shortest-path \
  -H "Content-Type: application/json" \
  -d '{"source_node": 0, "target_node": 10}'
```

## Configuration

All configuration is managed through environment variables or `.env` file:

### Model Configuration
- `MODEL__ARCHITECTURE`: Model architecture (default: "Unet")
- `MODEL__ENCODER_NAME`: Encoder backbone (default: "resnet34")
- `MODEL__ATTENTION_TYPE`: Attention mechanism (default: "scse")

### Inference Configuration
- `INFERENCE__DEVICE`: Device for inference (default: "cuda")
- `INFERENCE__IMAGE_SIZE`: Input image size (default: "(512, 512)")
- `INFERENCE__THRESHOLD`: Binary threshold (default: 0.5)

### Post-processing Configuration
- `POSTPROCESS__MORPHOLOGY_KERNEL_SIZE`: Kernel size (default: 3)
- `POSTPROCESS__MIN_AREA_THRESHOLD`: Minimum area (default: 100)

### Graph Configuration
- `GRAPH__NODE_DISTANCE_THRESHOLD`: Node merge distance (default: 10)
- `GRAPH__MIN_EDGE_LENGTH`: Minimum edge length (default: 5)

## Project Structure

```
backend/
├── api/                    # API routes and schemas
│   ├── __init__.py
│   ├── routes.py          # FastAPI endpoints
│   └── schemas.py         # Pydantic models
├── inference/             # Model loading and prediction
│   ├── __init__.py
│   ├── model_loader.py    # Model management
│   └── predictor.py       # Inference logic
├── preprocessing/         # Post-processing operations
│   ├── __init__.py
│   └── postprocess.py     # Morphological operations
├── graph/                 # Graph extraction
│   ├── __init__.py
│   ├── skeleton.py        # Skeletonization
│   └── graph_builder.py   # Graph construction
├── analytics/             # Metrics and analytics
│   ├── __init__.py
│   └── road_analytics.py  # Network analysis
├── utils/                 # Utility functions
│   ├── __init__.py
│   ├── logger.py          # Logging setup
│   ├── image_utils.py     # Image operations
│   └── visualization.py   # Visualization tools
├── checkpoints/           # Model checkpoints
├── outputs/               # Output files
├── logs/                  # Log files
├── config.py              # Configuration management
├── main.py                # FastAPI application
├── requirements.txt       # Dependencies
└── .env.example           # Environment template
```

## Response Format

The `/predict` endpoint returns:

```json
{
  "success": true,
  "message": "Road network extraction completed successfully",
  "results": {
    "segmentation_shape": [512, 512],
    "postprocess_stats": {
      "original_road_pixels": 45230,
      "processed_road_pixels": 44890,
      "components_removed": 12
    },
    "skeleton_stats": {
      "skeleton_pixels": 8920,
      "compression_ratio": 0.198
    },
    "graph_stats": {
      "num_nodes": 156,
      "num_edges": 189,
      "num_junctions": 45,
      "num_endpoints": 111
    },
    "graph": {
      "num_nodes": 156,
      "num_edges": 189,
      "nodes": [...],
      "edges": [...]
    },
    "analytics": {
      "basic_metrics": {...},
      "connectivity_metrics": {...},
      "density_metrics": {...},
      "tortuosity_metrics": {...},
      "centrality_metrics": {...}
    },
    "visualizations": {
      "segmentation": "base64_encoded_image",
      "skeleton": "base64_encoded_image",
      "graph": "base64_encoded_image"
    }
  }
}
```

## Development

### Running Tests
```bash
pytest tests/
```

### Code Quality
```bash
# Format code
black backend/

# Type checking
mypy backend/

# Linting
flake8 backend/
```

## Deployment

### Docker (Recommended)

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t road-extraction-api .
docker run -p 8000:8000 road-extraction-api
```

### Production Considerations

1. **Use a production ASGI server**: Gunicorn with Uvicorn workers
2. **Enable HTTPS**: Use reverse proxy (Nginx) with SSL
3. **Configure CORS**: Restrict allowed origins
4. **Add authentication**: JWT tokens or API keys
5. **Rate limiting**: Prevent abuse
6. **Monitoring**: Add Prometheus metrics
7. **Logging**: Centralized logging (ELK stack)

## License

MIT License

## Authors

Research-grade AI system for road network extraction
