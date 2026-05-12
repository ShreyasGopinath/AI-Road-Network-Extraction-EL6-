# Quick Start Guide

## Option 1: Quick Start Script (Recommended)

```bash
cd backend
./start.sh
```

This script will:
1. Create virtual environment
2. Install dependencies
3. Create necessary directories
4. Run setup verification
5. Start the server

## Option 2: Manual Setup

### 1. Create Virtual Environment
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment
```bash
cp .env.example .env
# Edit .env with your settings
```

### 4. Add Model Checkpoint
```bash
# Place your trained model in checkpoints/
cp /path/to/your/model.pth checkpoints/
```

### 5. Verify Setup
```bash
python test_setup.py
```

### 6. Start Server
```bash
python main.py
```

## Option 3: Docker

### Build and Run
```bash
cd backend
docker-compose up --build
```

### Or with Docker only
```bash
docker build -t road-extraction-api .
docker run -p 8000:8000 -v $(pwd)/checkpoints:/app/checkpoints road-extraction-api
```

## Testing the API

### 1. Using the Web Interface
Visit http://localhost:8000/docs

### 2. Using the Python Client
```bash
python client_example.py
```

### 3. Using cURL
```bash
# Health check
curl http://localhost:8000/api/v1/health

# Load model
curl -X POST http://localhost:8000/api/v1/model/load

# Predict
curl -X POST http://localhost:8000/api/v1/predict \
  -F "file=@your_image.jpg" \
  -F "extract_graph=true"
```

## Troubleshooting

### CUDA not available
If you don't have a GPU, edit `.env`:
```
INFERENCE__DEVICE=cpu
```

### Port already in use
Change the port in `main.py` or use:
```bash
uvicorn main:app --port 8001
```

### Model not loading
Ensure your checkpoint is in `backend/checkpoints/` and is a valid PyTorch model file.

## Next Steps

1. Place your trained Attention U-Net checkpoint in `checkpoints/`
2. Test with sample satellite images
3. Adjust configuration in `.env` for your use case
4. Deploy to production using Docker or cloud services
