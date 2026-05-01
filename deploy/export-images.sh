#!/bin/bash

# Script to export Docker images for offline deployment

set -e

echo "Exporting Docker images for offline deployment..."

IMAGES_DIR="./images"
mkdir -p "$IMAGES_DIR"

# Build the images first
echo "Building images..."
cd ..
docker-compose build

# Export images
echo "Exporting frontend image..."
docker save loomin-docs-frontend:latest -o "$IMAGES_DIR/frontend.tar"

echo "Exporting backend image..."
docker save loomin-docs-backend:latest -o "$IMAGES_DIR/backend.tar"

echo "Exporting Ollama image..."
docker pull ollama/ollama:latest
docker save ollama/ollama:latest -o "$IMAGES_DIR/ollama.tar"

echo ""
echo "Images exported successfully to $IMAGES_DIR/"
echo "Total size:"
du -sh "$IMAGES_DIR"
