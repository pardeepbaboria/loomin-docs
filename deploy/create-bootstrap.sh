#!/bin/bash

# Script to create the complete bootstrap package

set -e

echo "=========================================="
echo "Creating Loomin-Docs Bootstrap Package"
echo "=========================================="

PACKAGE_NAME="loomin_docs_bootstrap"
PACKAGE_DIR="./$PACKAGE_NAME"

# Create package directory
echo "Creating package directory..."
mkdir -p "$PACKAGE_DIR"

# Copy project files
echo "Copying project files..."
cd ..
cp -r backend frontend docker-compose.yml README.md "deploy/$PACKAGE_DIR/"

# Copy deployment scripts
echo "Copying deployment scripts..."
cp deploy/setup.sh "deploy/$PACKAGE_DIR/"
chmod +x "deploy/$PACKAGE_DIR/setup.sh"

# Copy RPMs if available
if [ -d "deploy/rpms" ]; then
    echo "Copying Docker RPMs..."
    cp -r deploy/rpms "$PACKAGE_DIR/"
fi

# Copy Docker images if available
if [ -d "deploy/images" ]; then
    echo "Copying Docker images..."
    cp -r deploy/images "$PACKAGE_DIR/"
fi

# Copy models if available
if [ -d "deploy/models" ]; then
    echo "Copying Ollama models..."
    cp -r deploy/models "$PACKAGE_DIR/"
fi

# Download docker-compose binary
echo "Downloading docker-compose binary..."
COMPOSE_VERSION="v2.40.0"
curl -L "https://github.com/docker/compose/releases/download/${COMPOSE_VERSION}/docker-compose-linux-x86_64" -o "deploy/$PACKAGE_DIR/docker-compose"
chmod +x "deploy/$PACKAGE_DIR/docker-compose"

# Create README for the package
cat > "deploy/$PACKAGE_DIR/INSTALL.md" << 'EOF'
# Loomin-Docs Installation Guide for RHEL 9

## Prerequisites
- Clean RHEL 9 installation
- Root access
- No internet connection required

## Installation Steps

1. Extract the bootstrap package:
   ```bash
   tar -xzf loomin_docs_bootstrap.tar.gz
   cd loomin_docs_bootstrap
   ```

2. Run the setup script as root:
   ```bash
   sudo ./setup.sh
   ```

3. Wait for the installation to complete (5-10 minutes)

4. Access the application:
   - Frontend: http://localhost
   - Backend API: http://localhost:8000

## Verification

Check that all services are running:
```bash
docker ps
```

You should see three containers:
- loomin-frontend
- loomin-backend
- loomin-ollama

## Troubleshooting

### Services not starting
```bash
docker-compose logs
```

### Restart services
```bash
docker-compose restart
```

### Stop services
```bash
docker-compose down
```

### Start services
```bash
docker-compose up -d
```

## Manual Model Loading

If models were not pre-loaded:
```bash
docker exec loomin-ollama ollama pull llama3
docker exec loomin-ollama ollama pull mistral
```

## Support

For issues, check the logs:
```bash
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f ollama
```
EOF

# Create archive
echo "Creating compressed archive..."
cd deploy
tar -czf "${PACKAGE_NAME}.tar.gz" "$PACKAGE_NAME"

# Cleanup
rm -rf "$PACKAGE_NAME"

echo ""
echo "=========================================="
echo "Bootstrap package created successfully!"
echo "=========================================="
echo ""
echo "Package: deploy/${PACKAGE_NAME}.tar.gz"
echo "Size: $(du -sh ${PACKAGE_NAME}.tar.gz | cut -f1)"
echo ""
echo "Transfer this file to the RHEL 9 VM and follow INSTALL.md"
echo ""
