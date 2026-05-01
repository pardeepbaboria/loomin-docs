#!/bin/bash

# Script to download Ollama models for offline deployment

set -e

echo "Downloading Ollama models..."

MODELS_DIR="./models"
mkdir -p "$MODELS_DIR"

# Start Ollama temporarily
echo "Starting temporary Ollama container..."
docker run -d --name ollama-temp -v "$(pwd)/$MODELS_DIR:/root/.ollama" ollama/ollama:latest

sleep 5

# Pull models
echo "Pulling llama3 model..."
docker exec ollama-temp ollama pull llama3

echo "Pulling mistral model..."
docker exec ollama-temp ollama pull mistral

# Stop and remove temporary container
echo "Cleaning up..."
docker stop ollama-temp
docker rm ollama-temp

echo ""
echo "Models downloaded successfully to $MODELS_DIR/"
echo "Total size:"
du -sh "$MODELS_DIR"
echo ""
echo "Copy this directory to the air-gapped system."
