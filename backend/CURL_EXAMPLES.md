# Production-Grade Modular FastAPI Backend
# cURL Command Reference

## Health Endpoints

### Basic Health Check
```bash
curl http://localhost:8000/api/v1/health
```

### Detailed Health Check
```bash
curl http://localhost:8000/api/v1/health/detailed
```

### Readiness Probe
```bash
curl http://localhost:8000/api/v1/health/ready
```

### Liveness Probe
```bash
curl http://localhost:8000/api/v1/health/live
```

---

## Model Management

### Load Model
```bash
curl -X POST http://localhost:8000/api/v1/model/load
```

### Load Model with Specific Checkpoint
```bash
curl -X POST "http://localhost:8000/api/v1/model/load?checkpoint_path=/path/to/model.pth"
```

### Get Model Information
```bash
curl http://localhost:8000/api/v1/model/info
```

### List Available Checkpoints
```bash
curl http://localhost:8000/api/v1/model/checkpoints
```

---

## Prediction

### Predict with Image Upload
```bash
curl -X POST http://localhost:8000/api/v1/predict \
  -F "file=@satellite_image.jpg"
```

### Predict with Options
```bash
curl -X POST http://localhost:8000/api/v1/predict \
  -F "file=@satellite_image.jpg" \
  -F "return_visualization=true" \
  -F "apply_postprocessing=true" \
  -F "return_probability=false" \
  -F "save_output=false"
```

### Predict and Save Output
```bash
curl -X POST http://localhost:8000/api/v1/predict \
  -F "file=@satellite_image.jpg" \
  -F "save_output=true"
```

---

## Graph Extraction

### Extract Graph
```bash
curl -X POST http://localhost:8000/api/v1/graph
```

### Extract Graph with Visualization
```bash
curl -X POST "http://localhost:8000/api/v1/graph?return_visualization=true"
```

---

## Analytics

### Compute Analytics
```bash
curl -X POST http://localhost:8000/api/v1/analytics
```

### Get Available Metrics
```bash
curl http://localhost:8000/api/v1/analytics/metrics
```

---

## Shortest Path

### Find Shortest Path
```bash
curl -X POST http://localhost:8000/api/v1/shortest-path \
  -H "Content-Type: application/json" \
  -d '{
    "source_node": 0,
    "target_node": 10
  }'
```

### Get Available Nodes
```bash
curl http://localhost:8000/api/v1/shortest-path/nodes
```

---

## Complete Workflow Example

```bash
#!/bin/bash

BASE_URL="http://localhost:8000/api/v1"

# 1. Check health
echo "1. Checking health..."
curl -s $BASE_URL/health | jq

# 2. Load model
echo -e "\n2. Loading model..."
curl -s -X POST $BASE_URL/model/load | jq

# 3. Predict
echo -e "\n3. Running prediction..."
curl -s -X POST $BASE_URL/predict \
  -F "file=@satellite_image.jpg" \
  -F "apply_postprocessing=true" | jq '.results | {road_pixels, road_percentage}'

# 4. Extract graph
echo -e "\n4. Extracting graph..."
curl -s -X POST $BASE_URL/graph | jq '.results | {num_nodes, num_edges}'

# 5. Compute analytics
echo -e "\n5. Computing analytics..."
curl -s -X POST $BASE_URL/analytics | jq '.results.basic_metrics'

# 6. Find shortest path
echo -e "\n6. Finding shortest path..."
curl -s -X POST $BASE_URL/shortest-path \
  -H "Content-Type: application/json" \
  -d '{"source_node": 0, "target_node": 5}' | jq
```

---

## Advanced Examples

### With Custom Headers
```bash
curl -X POST http://localhost:8000/api/v1/predict \
  -H "X-Custom-Header: value" \
  -F "file=@satellite_image.jpg" \
  -v  # Verbose to see response headers
```

### Save Response to File
```bash
curl -X POST http://localhost:8000/api/v1/predict \
  -F "file=@satellite_image.jpg" \
  -o response.json
```

### Pretty Print JSON Response
```bash
curl -s http://localhost:8000/api/v1/health | jq '.'
```

### Extract Specific Fields
```bash
# Get only road pixels
curl -s -X POST http://localhost:8000/api/v1/predict \
  -F "file=@satellite_image.jpg" | jq '.results.road_pixels'

# Get only graph statistics
curl -s -X POST http://localhost:8000/api/v1/graph | jq '.results | {num_nodes, num_edges}'
```

### Measure Response Time
```bash
curl -w "\nTime: %{time_total}s\n" \
  -X POST http://localhost:8000/api/v1/predict \
  -F "file=@satellite_image.jpg"
```

### Check Response Headers
```bash
curl -I http://localhost:8000/api/v1/health
```

---

## Error Handling Examples

### Invalid Endpoint (404)
```bash
curl http://localhost:8000/api/v1/invalid
```

### Invalid File Type (400)
```bash
curl -X POST http://localhost:8000/api/v1/predict \
  -F "file=@document.txt"
```

### Missing Required Field (422)
```bash
curl -X POST http://localhost:8000/api/v1/shortest-path \
  -H "Content-Type: application/json" \
  -d '{"source_node": 0}'  # Missing target_node
```

---

## Monitoring Examples

### Continuous Health Monitoring
```bash
watch -n 5 'curl -s http://localhost:8000/api/v1/health | jq'
```

### Log Response Times
```bash
for i in {1..10}; do
  curl -w "Request $i: %{time_total}s\n" \
    -s -o /dev/null \
    http://localhost:8000/api/v1/health
done
```

### Check System Metrics
```bash
curl -s http://localhost:8000/api/v1/health/detailed | \
  jq '{cpu: .system.cpu_percent, memory: .system.memory.percent, gpu: .gpu.available}'
```

---

## Batch Processing Example

```bash
#!/bin/bash

# Process multiple images
for image in images/*.jpg; do
  echo "Processing $image..."
  curl -s -X POST http://localhost:8000/api/v1/predict \
    -F "file=@$image" \
    -F "save_output=true" | jq '.results.road_pixels'
done
```

---

## Notes

- Replace `localhost:8000` with your server address
- Install `jq` for JSON formatting: `brew install jq` (macOS) or `apt-get install jq` (Linux)
- Use `-s` flag for silent mode (no progress bar)
- Use `-v` flag for verbose output (includes headers)
- Use `-o` flag to save response to file
