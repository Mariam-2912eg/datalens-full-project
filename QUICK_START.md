# DataLens MVP - Quick Start Guide

Get the DataLens analytics platform running in under 5 minutes!

## 🚀 Fastest Deployment (Docker)

### Prerequisites
- Docker & Docker Compose installed
- 4GB+ RAM available
- Ports 80, 5000, 3000 available

### 1-Command Deployment
```bash
# Extract the package
tar -xzf datalens-mvp-complete.tar.gz
cd datalens-mvp-complete

# Start everything
docker-compose up --build -d
```

### Access Your Application
- **Web App**: http://localhost
- **API**: http://localhost/api
- **Demo Login**: admin@demo.com / password123

## 🏃‍♂️ Local Development (5 minutes)

### Backend Setup
```bash
cd datalens-backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python src/main.py &
```

### Frontend Setup
```bash
cd datalens-frontend
npm install -g pnpm
pnpm install
pnpm run dev &
```

### Initialize Database
```bash
python simple_seeder.py
```

### Access
- Frontend: http://localhost:5173
- Backend: http://localhost:5000

## 📊 Demo Data Included

The MVP comes with realistic test data:
- **10 Tenants** (companies)
- **38 Users** (various roles)
- **7,818 Sales Records**
- **$12.7M Total Revenue**

## 🔑 Demo Credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@demo.com | password123 |

## 🎯 Key Features Ready to Test

### ✅ Multi-Tenant Dashboard
- Real-time analytics charts
- Revenue, sales, and performance metrics
- Interactive data visualizations

### ✅ Data Upload
- CSV file upload with validation
- Automatic data processing
- Error handling and feedback

### ✅ User Management
- Role-based access (Admin/Analyst/Viewer)
- JWT authentication
- Secure session management

### ✅ API Endpoints
- RESTful API with full CRUD operations
- Authentication and authorization
- Health monitoring

## 🔧 Configuration

### Environment Variables
Create `.env` file:
```env
# Backend
FLASK_ENV=development
SECRET_KEY=dev-secret-key
JWT_SECRET_KEY=dev-jwt-secret

# Frontend
REACT_APP_API_URL=http://localhost:5000
```

## 🐛 Troubleshooting

### Port Conflicts
```bash
# Check what's using ports
lsof -i :80 -i :5000 -i :3000

# Kill processes if needed
sudo kill -9 <PID>
```

### Database Issues
```bash
# Reset database
rm datalens-backend/src/database/app.db
python simple_seeder.py
```

### Docker Issues
```bash
# Reset everything
docker-compose down -v
docker-compose up --build
```

## 📱 Mobile Testing

The application is fully responsive. Test on:
- Desktop browsers
- Mobile browsers
- Tablet devices

## 🚀 Production Deployment

For production deployment, see `DEPLOYMENT.md` for:
- Cloud deployment (AWS/GCP/Azure)
- SSL configuration
- Database migration
- Monitoring setup

## 📞 Support

- Check `README.md` for detailed documentation
- Review `DEPLOYMENT.md` for production setup
- API documentation available at `/api/docs`

---

**🎉 Congratulations! Your DataLens MVP is ready to use!**

