# Loomin-Docs Deployment Guide

## Preparation (On Internet-Connected Machine)

### Step 1: Download Docker RPMs

```bash
cd deploy
./download-rpms.sh
```

This downloads all necessary Docker packages for RHEL 9.

### Step 2: Export Docker Images

```bash
cd deploy
./export-images.sh
```

This builds and exports all Docker images as tar files.

### Step 3: Download Ollama Models

```bash
cd deploy
./download-models.sh
```

This downloads Llama3 and Mistral model weights.

### Step 4: Create Bootstrap Package

```bash
cd deploy
./create-bootstrap.sh
```

This creates a complete `loomin_docs_bootstrap.tar.gz` package containing:
- Application source code
- Docker RPMs
- Docker images (tar files)
- Ollama model weights
- Setup scripts
- Documentation

## Deployment (On Air-Gapped RHEL 9)

### Step 1: Transfer Bootstrap Package

Transfer `loomin_docs_bootstrap.tar.gz` to the RHEL 9 VM using:
- USB drive
- SCP (if available)
- Physical media

### Step 2: Extract Package

```bash
tar -xzf loomin_docs_bootstrap.tar.gz
cd loomin_docs_bootstrap
```

### Step 3: Run Setup Script

```bash
sudo ./setup.sh
```

The script will:
1. Install Docker from local RPMs
2. Load Docker images from tar files
3. Copy Ollama model weights
4. Start all services with docker-compose

### Step 4: Verify Installation

```bash
# Check running containers
docker ps

# Check logs
docker-compose logs -f

# Test API
curl http://localhost:8000/health

# Access frontend
# Open browser to http://localhost
```

## Post-Deployment

### Running Verification Tests

```bash
cd deploy
python3 verify-rag.py
```

This script tests:
- RAG faithfulness (no hallucinations)
- Citation accuracy
- Response quality
- System integration

### Monitoring

Check service health:
```bash
curl http://localhost:8000/health
```

View logs:
```bash
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f ollama
```

### Managing Services

Start services:
```bash
docker-compose up -d
```

Stop services:
```bash
docker-compose down
```

Restart services:
```bash
docker-compose restart
```

## Configuration

### Backend Configuration

Edit `backend/app/main.py` to configure:
- CORS settings
- API endpoints
- Database path

### Frontend Configuration

Edit `frontend/.env`:
```
REACT_APP_API_URL=http://localhost:8000
```

### Ollama Configuration

Add custom models:
```bash
docker exec loomin-ollama ollama pull <model-name>
```

List available models:
```bash
docker exec loomin-ollama ollama list
```

## Troubleshooting

### Services Won't Start

1. Check Docker is running:
   ```bash
   systemctl status docker
   ```

2. Check logs:
   ```bash
   docker-compose logs
   ```

3. Verify images are loaded:
   ```bash
   docker images
   ```

### Ollama Models Not Loading

1. Check model directory:
   ```bash
   docker exec loomin-ollama ls -la /root/.ollama
   ```

2. Manually pull models:
   ```bash
   docker exec loomin-ollama ollama pull llama3
   ```

### Backend Connection Issues

1. Check backend is running:
   ```bash
   curl http://localhost:8000/health
   ```

2. Check network:
   ```bash
   docker network ls
   docker network inspect loomin-network
   ```

### Frontend Not Loading

1. Check nginx logs:
   ```bash
   docker logs loomin-frontend
   ```

2. Verify port 80 is available:
   ```bash
   netstat -tulpn | grep :80
   ```

## Security Considerations

### PII Sanitization

The system automatically sanitizes:
- Email addresses
- Phone numbers
- SSNs
- Credit card numbers
- API keys
- IP addresses

### Network Isolation

All services run in an isolated Docker network with no external access.

### Data Persistence

Data is stored in Docker volumes:
- `ollama_data`: Model weights and cache
- `backend_data`: SQLite database and uploaded files

## Performance Tuning

### Adjust Context Window

Edit model configuration in Ollama:
```bash
docker exec -it loomin-ollama bash
ollama show llama3 --modelfile > Modelfile
# Edit Modelfile to adjust num_ctx
ollama create llama3-custom -f Modelfile
```

### Optimize RAG Retrieval

Edit `backend/app/rag_engine.py`:
- Adjust `chunk_size` (default: 500)
- Adjust `overlap` (default: 50)
- Adjust `top_k` for retrieval (default: 3)

## Backup and Recovery

### Backup Data

```bash
docker-compose down
tar -czf loomin-backup.tar.gz \
  /var/lib/docker/volumes/loomin-docs_ollama_data \
  /var/lib/docker/volumes/loomin-docs_backend_data
```

### Restore Data

```bash
docker-compose down
tar -xzf loomin-backup.tar.gz -C /
docker-compose up -d
```

## Maintenance

### Update Application

1. Build new images
2. Export as tar files
3. Transfer to air-gapped system
4. Load new images:
   ```bash
   docker load -i new-image.tar
   ```
5. Restart services:
   ```bash
   docker-compose up -d
   ```

### Clean Up

Remove unused images:
```bash
docker image prune -a
```

Remove unused volumes:
```bash
docker volume prune
```

## Support

For issues or questions:
1. Check logs: `docker-compose logs`
2. Run verification: `python3 deploy/verify-rag.py`
3. Review documentation in README.md
