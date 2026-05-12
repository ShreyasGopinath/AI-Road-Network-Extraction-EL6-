# Production-Grade Modular FastAPI Backend

## 🎯 Architecture Overview

This is a **production-grade, modular FastAPI backend** with clean architecture and separation of concerns.

### Modular Router Structure

```
api/
├── routers/
│   ├── health.py          → Health checks & monitoring
│   ├── model.py           → Model management
│   ├── predict.py         → Segmentation operations
│   ├── graph.py           → Graph extraction
│   ├── analytics.py       → Metrics computation
│   └── shortest_path.py   → Path finding
├── middleware.py          → Logging & error handling
├── exceptions.py          → Exception handlers
└── schemas.py             → Pydantic models
```

---

## 🚀 API Endpoints

### 1. Health Endpoints (`/api/v1/health`)

#### `GET /api/v1/health`
Basic health check
```bash
curl http://localhost:8000/api/v1/health
```

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "model_loaded": true
}
```

#### `GET /api/v1/health/detailed`
Detailed health with system metrics
```bash
curl http://localhost:8000/api/v1/health/detailed
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T12:00:00",
  "system": {
    "cpu_percent": 25.5,
    "memory": {"total_gb": 16.0, "available_gb": 8.5},
    "disk": {"total_gb": 500.0, "free_gb": 250.0}
  },
  "gpu": {
    "available": true,
    "device_count": 1,
    "device_name": "NVIDIA GeForce RTX 3080"
  }
}
```

#### `GET /api/v1/health/ready`
Kubernetes readiness probe

#### `GET /api/v1/health/live`
Kubernetes liveness probe

---

### 2. Model Endpoints (`/api/v1/model`)

#### `POST /api/v1/model/load`
Load the segmentation model
```bash
curl -X POST http://localhost:8000/api/v1/model/load
```

**Optional Parameters:**
- `checkpoint_path`: Path to specific checkpoint

**Response:**
```json
{
  "success": true,
  "message": "Model loaded successfully",
  "model_info": {
    "architecture": "Unet",
    "encoder": "resnet34",
    "total_parameters": 24436546
  }
}
```

#### `GET /api/v1/model/info`
Get model information

#### `GET /api/v1/model/checkpoints`
List available checkpoints

---

### 3. Prediction Endpoint (`/api/v1/predict`)

#### `POST /api/v1/predict`
Perform road segmentation

```bash
curl -X POST http://localhost:8000/api/v1/predict \
  -F "file=@satellite_image.jpg" \
  -F "apply_postprocessing=true" \
  -F "return_visualization=true"
```

**Parameters:**
- `file` (required): Image file
- `return_visualization`: Return overlay visualization
- `return_probability`: Return probability map
- `apply_postprocessing`: Apply morphological operations
- `save_output`: Save results to disk

**Response:**
```json
{
  "success": true,
  "message": "Segmentation completed successfully",
  "results": {
    "image_shape": [512, 512, 3],
    "segmentation_shape": [512, 512],
    "road_pixels": 45230,
    "road_percentage": 17.25,
    "postprocess_stats": {
      "original_road_pixels": 45230,
      "processed_road_pixels": 44890,
      "components_removed": 12
    }
  }
}
```

---

### 4. Graph Endpoint (`/api/v1/graph`)

#### `POST /api/v1/graph`
Extract road network graph from segmentation

```bash
curl -X POST http://localhost:8000/api/v1/graph?return_visualization=true
```

**Parameters:**
- `return_visualization`: Return graph visualization

**Response:**
```json
{
  "success": true,
  "message": "Graph extraction completed successfully",
  "results": {
    "num_nodes": 156,
    "num_edges": 189,
    "nodes": [
      {
        "id": 0,
        "position": [120, 340],
        "type": "junction",
        "degree": 3
      }
    ],
    "edges": [
      {
        "source": 0,
        "target": 1,
        "length": 45.2
      }
    ],
    "skeleton_stats": {
      "skeleton_pixels": 8920,
      "compression_ratio": 0.198
    }
  }
}
```

---

### 5. Analytics Endpoint (`/api/v1/analytics`)

#### `POST /api/v1/analytics`
Compute comprehensive road network analytics

```bash
curl -X POST http://localhost:8000/api/v1/analytics
```

**Response:**
```json
{
  "success": true,
  "message": "Analytics computed successfully",
  "results": {
    "basic_metrics": {
      "num_nodes": 156,
      "num_edges": 189,
      "average_degree": 2.42,
      "num_connected_components": 3
    },
    "connectivity_metrics": {
      "node_connectivity": 1,
      "average_clustering": 0.15
    },
    "density_metrics": {
      "total_road_length_pixels": 8920,
      "road_density": 0.034
    },
    "tortuosity_metrics": {
      "average_tortuosity": 1.12,
      "max_tortuosity": 1.85
    },
    "centrality_metrics": {
      "max_degree_centrality": 0.045
    }
  }
}
```

#### `GET /api/v1/analytics/metrics`
Get list of available metrics

---

### 6. Shortest Path Endpoint (`/api/v1/shortest-path`)

#### `POST /api/v1/shortest-path`
Find shortest path between two nodes

```bash
curl -X POST http://localhost:8000/api/v1/shortest-path \
  -H "Content-Type: application/json" \
  -d '{"source_node": 0, "target_node": 10}'
```

**Request Body:**
```json
{
  "source_node": 0,
  "target_node": 10
}
```

**Response:**
```json
{
  "success": true,
  "path": [0, 3, 7, 10],
  "path_length": 125.5,
  "num_nodes": 4,
  "coordinates": [
    [120, 340],
    [135, 355],
    [150, 370],
    [165, 385]
  ]
}
```

#### `GET /api/v1/shortest-path/nodes`
Get list of available nodes

---

## 🔄 Complete Workflow

### Step-by-Step Process

```python
import requests

base_url = "http://localhost:8000/api/v1"

# 1. Load model
requests.post(f"{base_url}/model/load")

# 2. Upload image and get segmentation
with open("satellite_image.jpg", "rb") as f:
    response = requests.post(
        f"{base_url}/predict",
        files={"file": f},
        params={"apply_postprocessing": True}
    )
segmentation = response.json()

# 3. Extract graph
graph_response = requests.post(f"{base_url}/graph")
graph = graph_response.json()

# 4. Compute analytics
analytics_response = requests.post(f"{base_url}/analytics")
analytics = analytics_response.json()

# 5. Find shortest path
path_response = requests.post(
    f"{base_url}/shortest-path",
    json={"source_node": 0, "target_node": 10}
)
path = path_response.json()
```

---

## 🏗️ Architecture Features

### ✅ Modular Design
- **Separate routers** for each domain
- **Clean separation** of concerns
- **Easy to extend** with new endpoints

### ✅ Async Operations
- All endpoints are **async**
- Non-blocking I/O
- High concurrency support

### ✅ Middleware Stack
- **Logging middleware**: Request/response logging
- **Error handling middleware**: Global error catching
- **CORS middleware**: Cross-origin support

### ✅ Exception Handling
- **HTTP exceptions**: Proper status codes
- **Validation errors**: Detailed error messages
- **General exceptions**: Graceful error handling

### ✅ Validation
- **Pydantic models** for request/response
- **Type checking** at runtime
- **Automatic documentation** generation

### ✅ Monitoring
- **Health checks**: Basic and detailed
- **Readiness probes**: Kubernetes-compatible
- **Liveness probes**: Service availability
- **System metrics**: CPU, memory, GPU

### ✅ Documentation
- **Auto-generated Swagger UI**: `/docs`
- **ReDoc**: `/redoc`
- **OpenAPI schema**: `/openapi.json`

---

## 📊 Response Format

All endpoints follow a consistent response format:

```json
{
  "success": true,
  "message": "Operation completed successfully",
  "results": { ... },
  "error": null
}
```

**Error Response:**
```json
{
  "success": false,
  "message": "Operation failed",
  "error": "Detailed error message",
  "results": null
}
```

---

## 🔐 Production Considerations

### Security
- [ ] Add authentication (JWT tokens)
- [ ] Add API key validation
- [ ] Configure CORS for specific origins
- [ ] Add rate limiting
- [ ] Enable HTTPS

### Monitoring
- [ ] Add Prometheus metrics
- [ ] Set up Grafana dashboards
- [ ] Configure alerting
- [ ] Add distributed tracing

### Performance
- [ ] Enable response caching
- [ ] Add request queuing
- [ ] Implement batch processing
- [ ] Optimize model inference

### Deployment
- [ ] Use production ASGI server (Gunicorn + Uvicorn)
- [ ] Set up load balancing
- [ ] Configure auto-scaling
- [ ] Add health check endpoints to load balancer

---

## 🧪 Testing

```bash
# Run test suite
python test_modular_api.py

# Test individual endpoints
curl http://localhost:8000/api/v1/health
curl -X POST http://localhost:8000/api/v1/model/load
```

---

## 📝 Logging

All requests are logged with:
- Request ID (UUID)
- Method and URL
- Client IP
- Processing time
- Status code

**Log Format:**
```
2024-01-01 12:00:00 - INFO - Request started [request_id=abc-123] [method=POST] [url=/api/v1/predict]
2024-01-01 12:00:05 - INFO - Request completed [request_id=abc-123] [status=200] [time=5.234s]
```

---

## 🎯 Key Improvements Over Monolithic Design

1. **Modularity**: Each router is independent
2. **Scalability**: Easy to scale individual components
3. **Maintainability**: Clear separation of concerns
4. **Testability**: Each router can be tested independently
5. **Documentation**: Auto-generated per router
6. **Flexibility**: Easy to add/remove features

---

## 📚 Additional Resources

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Python Client**: `client_modular.py`
- **Test Script**: `test_modular_api.py`
