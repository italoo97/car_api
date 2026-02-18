# Deploy

This guide provides instructions for deploying the Car API to production environments.

## Deployment Options

| Option | Description | Complexity |
|--------|-------------|------------|
| Docker | Containerized deployment | Medium |
| Traditional VM | Direct server deployment | Low |
| Cloud Platform | AWS, GCP, Azure | Medium |
| PaaS | Heroku, Railway, Render | Low |

## Prerequisites

- Production database (PostgreSQL recommended)
- Domain name (optional)
- SSL certificate
- Environment variables configured

## Environment Configuration

### Production .env

```bash
# Database (PostgreSQL recommended)
DATABASE_URL=postgresql+asyncpg://user:password@host:5432/car_api

# JWT (use strong secret)
JWT_SECRET_KEY=your-super-secure-production-key-min-64-chars
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=15

# Optional
LOG_LEVEL=INFO
```

### Security Checklist

- [ ] Strong JWT_SECRET_KEY (64+ characters)
- [ ] Short token expiration (15-30 minutes)
- [ ] HTTPS enabled
- [ ] Database credentials secured
- [ ] Debug mode disabled
- [ ] CORS configured properly

## Docker Deployment

### Dockerfile

```dockerfile
FROM python:3.13-slim

WORKDIR /app

# Install Poetry
RUN pip install poetry

# Copy dependency files
COPY pyproject.toml poetry.lock ./

# Install dependencies
RUN poetry config virtualenvs.create false \
    && poetry install --no-dev --no-interaction

# Copy application
COPY . .

# Run migrations
RUN poetry run alembic upgrade head

# Expose port
EXPOSE 8000

# Start server
CMD ["uvicorn", "car_api.app:app", "--host", "0.0.0.0", "--port", "8000"]
```

### docker-compose.yml

```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql+asyncpg://user:pass@db:5432/car_api
      - JWT_SECRET_KEY=${JWT_SECRET_KEY}
    depends_on:
      - db
    restart: unless-stopped

  db:
    image: postgres:15
    environment:
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
      - POSTGRES_DB=car_api
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped

volumes:
  postgres_data:
```

### Build and Run

```bash
# Build
docker-compose build

# Start
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop
docker-compose down
```

## Production Server (Uvicorn + Gunicorn)

### Install Production Dependencies

```bash
poetry add gunicorn
```

### Gunicorn Configuration

```python
# gunicorn_conf.py
bind = "0.0.0.0:8000"
workers = 4
worker_class = "uvicorn.workers.UvicornWorker"
timeout = 120
keepalive = 5
```

### Start Server

```bash
poetry run gunicorn car_api.app:app -c gunicorn_conf.py
```

## Nginx Reverse Proxy

### Nginx Configuration

```nginx
server {
    listen 80;
    server_name api.example.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### HTTPS Configuration

```nginx
server {
    listen 443 ssl http2;
    server_name api.example.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## Database Migration in Production

```bash
# Run migrations before starting
poetry run alembic upgrade head

# Verify migration
poetry run alembic current
```

## CI/CD Pipeline

### GitHub Actions

```yaml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.13'
      
      - name: Install Poetry
        run: pip install poetry
      
      - name: Install dependencies
        run: poetry install
      
      - name: Run tests
        run: poetry run pytest
      
      - name: Run linter
        run: poetry run task lint
      
      - name: Deploy to server
        uses: appleboy/ssh-action@master
        with:
          host: ${{ secrets.SERVER_HOST }}
          username: ${{ secrets.SERVER_USER }}
          key: ${{ secrets.SSH_KEY }}
          script: |
            cd /path/to/car_api
            git pull
            poetry install --no-dev
            poetry run alembic upgrade head
            sudo systemctl restart car_api
```

## Systemd Service

### Service File

```ini
# /etc/systemd/system/car_api.service
[Unit]
Description=Car API Service
After=network.target

[Service]
Type=notify
User=www-data
Group=www-data
WorkingDirectory=/path/to/car_api
Environment="PATH=/path/to/.venv/bin"
ExecStart=/path/to/.venv/bin/uvicorn car_api.app:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

### Manage Service

```bash
# Enable
sudo systemctl enable car_api

# Start
sudo systemctl start car_api

# Check status
sudo systemctl status car_api

# View logs
sudo journalctl -u car_api -f
```

## Monitoring

### Health Check Endpoint

```bash
curl https://api.example.com/health_check
```

Expected response:
```json
{"status": "ok"}
```

### Logging

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

### Metrics to Monitor

| Metric | Tool | Alert Threshold |
|--------|------|-----------------|
| Response time | Prometheus | > 500ms |
| Error rate | Prometheus | > 1% |
| Memory usage | System metrics | > 80% |
| CPU usage | System metrics | > 80% |
| Database connections | PostgreSQL | > 80% |

## Backup Strategy

### Database Backup

```bash
# PostgreSQL backup
pg_dump -U user car_api > backup_$(date +%Y%m%d).sql

# Restore
psql -U user car_api < backup_20250218.sql
```

### Backup Schedule

| Type | Frequency | Retention |
|------|-----------|-----------|
| Full backup | Daily | 7 days |
| Incremental | Hourly | 24 hours |
| Off-site | Weekly | 30 days |

## Rollback Procedure

### Application Rollback

```bash
# Git rollback
git revert HEAD
git push

# Restart service
sudo systemctl restart car_api
```

### Database Rollback

```bash
# Rollback one migration
poetry run alembic downgrade -1

# Rollback to specific version
poetry run alembic downgrade <revision_id>
```

## Performance Optimization

### Worker Configuration

```bash
# Formula: (2 x $num_cores) + 1
# For 4 cores: 9 workers
gunicorn car_api.app:app -w 9 -k uvicorn.workers.UvicornWorker
```

### Database Connection Pool

```python
from sqlalchemy.ext.asyncio import create_async_engine

engine = create_async_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=40,
    pool_pre_ping=True
)
```

### Caching

Consider adding Redis for caching:

```bash
poetry add redis
```

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Connection refused | Check firewall, ensure port 8000 is open |
| Database errors | Verify connection string, run migrations |
| Memory leaks | Check worker count, enable garbage collection |
| Slow responses | Enable query logging, add indexes |

### Debug Commands

```bash
# Check service status
sudo systemctl status car_api

# View logs
sudo journalctl -u car_api -n 100

# Test endpoint
curl -v https://api.example.com/health_check

# Check database
psql -U user -d car_api -c "SELECT version();"
```
