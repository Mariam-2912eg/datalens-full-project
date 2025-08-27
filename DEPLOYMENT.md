# DataLens Deployment Guide

This guide provides step-by-step instructions for deploying the DataLens analytics platform in various environments.

## 🎯 Deployment Options

### 1. Local Development
### 2. Docker Compose (Recommended for MVP)
### 3. Cloud Deployment (AWS/GCP/Azure)
### 4. Kubernetes Deployment

---

## 🏠 Local Development Deployment

### Prerequisites
- Python 3.11+
- Node.js 18+
- Git

### Step 1: Clone and Setup Backend
```bash
# Clone the repository
git clone <repository-url>
cd datalens

# Setup backend
cd datalens-backend
python -m venv venv

# Activate virtual environment
# Linux/Mac:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup database
cd ..
python test_data_generator.py
python simple_seeder.py
```

### Step 2: Setup Frontend
```bash
cd datalens-frontend

# Install pnpm if not already installed
npm install -g pnpm

# Install dependencies
pnpm install
```

### Step 3: Run the Application
```bash
# Terminal 1: Start backend
cd datalens-backend
source venv/bin/activate
python src/main.py

# Terminal 2: Start frontend
cd datalens-frontend
pnpm run dev
```

### Access the Application
- Frontend: http://localhost:5173
- Backend API: http://localhost:5000
- Demo Login: admin@demo.com / password123

---

## 🐳 Docker Compose Deployment (Recommended)

### Prerequisites
- Docker 20.10+
- Docker Compose 2.0+

### Step 1: Prepare Environment
```bash
# Clone the repository
git clone <repository-url>
cd datalens

# Generate test data
python test_data_generator.py
python simple_seeder.py
```

### Step 2: Configure Environment Variables
```bash
# Create environment file
cp .env.example .env

# Edit .env file with your settings
nano .env
```

Example `.env` file:
```env
# Backend Configuration
FLASK_ENV=production
SECRET_KEY=your-super-secret-key-change-this
JWT_SECRET_KEY=your-jwt-secret-key-change-this
DATABASE_URL=sqlite:///database/app.db

# Frontend Configuration
REACT_APP_API_URL=http://localhost:5000

# Database Configuration
POSTGRES_DB=datalens
POSTGRES_USER=datalens_user
POSTGRES_PASSWORD=secure_password
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
```

### Step 3: Deploy with Docker Compose
```bash
# Build and start all services
docker-compose up --build

# Or run in background
docker-compose up -d --build

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Step 4: Access the Application
- Application: http://localhost
- Backend API: http://localhost/api
- Demo Login: admin@demo.com / password123

### Docker Compose Services
- **nginx**: Reverse proxy (port 80)
- **backend**: Flask API (internal port 5000)
- **frontend**: React app (internal port 3000)
- **redis**: Caching layer (port 6379)

---

## ☁️ Cloud Deployment

### AWS Deployment

#### Option A: ECS with Fargate
```bash
# 1. Build and push images to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Build and tag images
docker build -t datalens-backend ./datalens-backend
docker build -t datalens-frontend ./datalens-frontend

docker tag datalens-backend:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/datalens-backend:latest
docker tag datalens-frontend:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/datalens-frontend:latest

# Push images
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/datalens-backend:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/datalens-frontend:latest

# 2. Create ECS task definition and service
# Use the provided ecs-task-definition.json
aws ecs create-service --cluster datalens-cluster --service-name datalens-service --task-definition datalens-task
```

#### Option B: Elastic Beanstalk
```bash
# 1. Install EB CLI
pip install awsebcli

# 2. Initialize EB application
eb init datalens-app

# 3. Create environment
eb create datalens-prod

# 4. Deploy
eb deploy
```

### Google Cloud Deployment

#### Cloud Run Deployment
```bash
# 1. Build and push to Container Registry
gcloud builds submit --tag gcr.io/PROJECT-ID/datalens-backend ./datalens-backend
gcloud builds submit --tag gcr.io/PROJECT-ID/datalens-frontend ./datalens-frontend

# 2. Deploy to Cloud Run
gcloud run deploy datalens-backend \
  --image gcr.io/PROJECT-ID/datalens-backend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated

gcloud run deploy datalens-frontend \
  --image gcr.io/PROJECT-ID/datalens-frontend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

### Azure Deployment

#### Container Instances
```bash
# 1. Create resource group
az group create --name datalens-rg --location eastus

# 2. Create container registry
az acr create --resource-group datalens-rg --name datalensregistry --sku Basic

# 3. Build and push images
az acr build --registry datalensregistry --image datalens-backend ./datalens-backend
az acr build --registry datalensregistry --image datalens-frontend ./datalens-frontend

# 4. Deploy container instances
az container create \
  --resource-group datalens-rg \
  --name datalens-backend \
  --image datalensregistry.azurecr.io/datalens-backend \
  --ports 5000
```

---

## ⚙️ Production Configuration

### Environment Variables

#### Backend Environment Variables
```env
# Flask Configuration
FLASK_ENV=production
SECRET_KEY=your-production-secret-key
JWT_SECRET_KEY=your-production-jwt-secret

# Database Configuration
DATABASE_URL=postgresql://user:password@host:port/database

# Redis Configuration (Optional)
REDIS_URL=redis://redis:6379/0

# File Upload Configuration
UPLOAD_FOLDER=/app/uploads
MAX_CONTENT_LENGTH=52428800  # 50MB

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=/app/logs/app.log
```

#### Frontend Environment Variables
```env
# API Configuration
REACT_APP_API_URL=https://api.yourdomain.com

# Analytics Configuration (Optional)
REACT_APP_GOOGLE_ANALYTICS_ID=GA_MEASUREMENT_ID
```

### Database Migration

#### PostgreSQL Setup
```sql
-- Create database and user
CREATE DATABASE datalens;
CREATE USER datalens_user WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE datalens TO datalens_user;

-- Update connection string
DATABASE_URL=postgresql://datalens_user:secure_password@localhost:5432/datalens
```

#### Migration Script
```bash
# Run migration script
python migrate_to_postgres.py
```

### SSL/TLS Configuration

#### Nginx SSL Configuration
```nginx
server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    ssl_certificate /etc/nginx/ssl/cert.pem;
    ssl_certificate_key /etc/nginx/ssl/key.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;
    ssl_prefer_server_ciphers off;

    # Your existing configuration...
}

# Redirect HTTP to HTTPS
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}
```

---

## 🔍 Monitoring & Logging

### Health Checks
```bash
# Backend health check
curl http://localhost:5000/api/health

# Expected response:
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00.000Z",
  "version": "1.0.0",
  "checks": {
    "database": "healthy",
    "disk": "healthy"
  }
}
```

### Logging Configuration

#### Backend Logging
```python
# Add to main.py
import logging
from logging.handlers import RotatingFileHandler

if not app.debug:
    file_handler = RotatingFileHandler('logs/app.log', maxBytes=10240, backupCount=10)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)
```

### Monitoring with Docker Compose

Add monitoring services to `docker-compose.yml`:
```yaml
  prometheus:
    image: prom/prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml

  grafana:
    image: grafana/grafana
    ports:
      - "3001:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
```

---

## 🚨 Troubleshooting

### Common Issues

#### Backend Issues
```bash
# Database connection errors
# Check database URL and credentials
echo $DATABASE_URL

# Permission errors
# Ensure proper file permissions
chmod -R 755 datalens-backend/src/database

# Port conflicts
# Check if port 5000 is in use
lsof -i :5000
```

#### Frontend Issues
```bash
# Build errors
# Clear node modules and reinstall
rm -rf node_modules package-lock.json
pnpm install

# API connection errors
# Check REACT_APP_API_URL environment variable
echo $REACT_APP_API_URL
```

#### Docker Issues
```bash
# Container startup failures
docker-compose logs backend
docker-compose logs frontend

# Network connectivity issues
docker network ls
docker network inspect datalens_default

# Volume mount issues
docker-compose down -v
docker-compose up --build
```

### Performance Optimization

#### Backend Optimization
- Enable database connection pooling
- Implement Redis caching
- Use database indexes
- Enable gzip compression

#### Frontend Optimization
- Enable code splitting
- Implement lazy loading
- Optimize bundle size
- Use CDN for static assets

---

## 📋 Deployment Checklist

### Pre-deployment
- [ ] Environment variables configured
- [ ] Database setup and migrated
- [ ] SSL certificates installed
- [ ] Domain DNS configured
- [ ] Firewall rules configured
- [ ] Backup strategy implemented

### Post-deployment
- [ ] Health checks passing
- [ ] Monitoring configured
- [ ] Logging working
- [ ] Performance testing completed
- [ ] Security scan completed
- [ ] Documentation updated

### Security Checklist
- [ ] Change default passwords
- [ ] Enable HTTPS
- [ ] Configure rate limiting
- [ ] Set up firewall rules
- [ ] Enable security headers
- [ ] Regular security updates

---

## 🔄 Maintenance

### Regular Tasks
- Monitor application logs
- Check disk space usage
- Update dependencies
- Backup database
- Monitor performance metrics

### Update Procedure
```bash
# 1. Backup current deployment
docker-compose exec backend python backup_db.py

# 2. Pull latest changes
git pull origin main

# 3. Rebuild and deploy
docker-compose up --build -d

# 4. Verify deployment
curl http://localhost/api/health
```

---

For additional support, please refer to the main README.md or create an issue in the repository.

