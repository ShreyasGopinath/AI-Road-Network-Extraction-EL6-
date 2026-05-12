#!/bin/bash

# Quick start script for Road Network Extraction API

echo "=========================================="
echo "Road Network Extraction API - Quick Start"
echo "=========================================="

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Create .env if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your configuration"
fi

# Create directories
echo "Creating directories..."
mkdir -p checkpoints outputs logs

# Run setup test
echo ""
echo "Running setup verification..."
python test_setup.py

# Check if test passed
if [ $? -eq 0 ]; then
    echo ""
    echo "=========================================="
    echo "Setup complete! Starting server..."
    echo "=========================================="
    echo ""
    echo "API will be available at:"
    echo "  - http://localhost:8000"
    echo "  - Docs: http://localhost:8000/docs"
    echo ""
    echo "Press Ctrl+C to stop the server"
    echo ""

    # Start server
    python main.py
else
    echo ""
    echo "Setup verification failed. Please fix the issues above."
    exit 1
fi
