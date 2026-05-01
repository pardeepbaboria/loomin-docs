#!/bin/bash

# Loomin-Docs Setup Script for RHEL 9 (Air-Gapped)
# This script installs Docker and sets up the Loomin-Docs application

set -e

echo "=========================================="
echo "Loomin-Docs Setup for RHEL 9"
echo "=========================================="

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo "Please run as root (use sudo)"
    exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RPMS_DIR="$SCRIPT_DIR/rpms"
IMAGES_DIR="$SCRIPT_DIR/images"
MODELS_DIR="$SCRIPT_DIR/models"

echo ""
echo "Step 1: Installing Docker from local RPMs..."
echo "--------------------------------------------"

if ! command -v docker &> /dev/null; then
    if [ -d "$RPMS_DIR" ]; then
        echo "Installing Docker RPM packages..."
        cd "$RPMS_DIR"
        yum localinstall -y *.rpm
        
        # Start and enable Docker
        systemctl start docker
        systemctl enable docker
        
        echo "Docker installed successfully!"
    else
        echo "ERROR: RPMs directory not found at $RPMS_DIR"
        echo "Please ensure the bootstrap package is complete."
        exit 1
    fi
else
    echo "Docker is already installed."
fi

# Verify Docker installation
if ! docker --version; then
    echo "ERROR: Docker installation failed"
    exit 1
fi

echo ""
echo "Step 2: Installing Docker Compose..."
echo "--------------------------------------------"

if ! command -v docker-compose &> /dev/null; then
    if [ -f "$SCRIPT_DIR/docker-compose" ]; then
        echo "Installing Docker Compose binary..."
        cp "$SCRIPT_DIR/docker-compose" /usr/local/bin/docker-compose
        chmod +x /usr/local/bin/docker-compose
        echo "Docker Compose installed successfully!"
    else
        echo "WARNING: docker-compose binary not found. Attempting to use docker compose plugin..."
    fi
fi

echo ""
echo "Step 3: Loading Docker images..."
echo "--------------------------------------------"

if [ -d "$IMAGES_DIR" ]; then
    echo "Loading pre-built Docker images..."
    
    for image in "$IMAGES_DIR"/*.tar; do
        if [ -f "$image" ]; then
            echo "Loading $(basename $image)..."
            docker load -i "$image"
        fi
    done
    
    echo "All images loaded successfully!"
else
    echo "WARNING: Images directory not found at $IMAGES_DIR"
    echo "You will need to build images manually."
fi

echo ""
echo "Step 4: Setting up Ollama models..."
echo "--------------------------------------------"

# Create Ollama data directory
mkdir -p /var/lib/ollama

if [ -d "$MODELS_DIR" ]; then
    echo "Copying Ollama model files..."
    cp -r "$MODELS_DIR"/* /var/lib/ollama/ 2>/dev/null || true
    echo "Models copied successfully!"
else
    echo "WARNING: Models directory not found at $MODELS_DIR"
    echo "You will need to pull models manually after startup."
fi

echo ""
echo "Step 5: Starting Loomin-Docs application..."
echo "--------------------------------------------"

# cd "$SCRIPT_DIR/.."

# Check if docker-compose.yml exists
if [ ! -f "docker-compose.yml" ]; then
    echo "ERROR: docker-compose.yml not found"
    exit 1
fi

# Start the application
if command -v docker-compose &> /dev/null; then
    docker-compose up -d
else
    docker compose up -d
fi

echo ""
echo "Step 6: Waiting for services to start..."
echo "--------------------------------------------"

sleep 10

# Check if Ollama needs models
echo "Checking Ollama models..."
docker exec loomin-ollama ollama list || true

# Pull default models if not present
if [ ! -d "$MODELS_DIR" ]; then
    echo "Pulling default models (this may take a while)..."
    docker exec loomin-ollama ollama pull llama3 || echo "Note: llama3 pull failed, may need manual intervention"
    docker exec loomin-ollama ollama pull mistral || echo "Note: mistral pull failed, may need manual intervention"
fi

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Loomin-Docs is now running:"
echo "  - Frontend: http://localhost"
echo "  - Backend API: http://localhost:8000"
echo "  - Ollama: http://localhost:11434"
echo ""
echo "To check status: docker ps"
echo "To view logs: docker-compose logs -f"
echo "To stop: docker-compose down"
echo ""
echo "If models were not pre-loaded, run:"
echo "  docker exec loomin-ollama ollama pull llama3"
echo "  docker exec loomin-ollama ollama pull mistral"
echo ""
