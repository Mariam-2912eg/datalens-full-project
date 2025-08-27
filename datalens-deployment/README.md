# DataLens - Multi-Tenant Analytics Platform

A comprehensive analytics platform built with Flask (backend) and React (frontend) that provides real-time business intelligence and data visualization capabilities for multiple tenants.

## 🚀 Features

### Core Functionality
- **Multi-tenant Architecture**: Secure data isolation between different organizations
- **Real-time Analytics Dashboard**: Interactive charts and visualizations
- **CSV Data Upload**: Easy data ingestion with validation
- **Role-based Access Control**: Admin, Analyst, and Viewer roles
- **RESTful API**: Comprehensive backend API with JWT authentication
- **Responsive Design**: Mobile-friendly user interface

### Technical Features
- **Authentication & Authorization**: JWT-based authentication with refresh tokens
- **Data Processing**: Automated data validation and processing
- **Billing Management**: Multi-tier subscription plans
- **API Management**: Tenant-specific API keys
- **Health Monitoring**: Built-in health checks and monitoring
- **Containerized Deployment**: Docker and Docker Compose ready

## 📋 Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose (for containerized deployment)
- Git

## 🛠️ Installation & Setup

### Option 1: Local Development

#### Backend Setup
```bash
cd datalens-backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

#### Frontend Setup
```bash
cd datalens-frontend
npm install -g pnpm
pnpm install
```

#### Database Setup
```bash
# Generate and seed test data
python test_data_generator.py
python simple_seeder.py
```

#### Running the Application
```bash
# Terminal 1: Backend
cd datalens-backend
source venv/bin/activate
python src/main.py

# Terminal 2: Frontend
cd datalens-frontend
pnpm run dev
```

### Option 2: Docker Deployment

```bash
# Build and run all services
docker-compose up --build

# Run in background
docker-compose up -d --build
```

## 🔧 Configuration

### Environment Variables

#### Backend (.env)
```env
FLASK_ENV=production
SECRET_KEY=your-secret-key-change-in-production
JWT_SECRET_KEY=your-jwt-secret-change-in-production
DATABASE_URL=sqlite:///database/app.db
```

#### Frontend (.env)
```env
REACT_APP_API_URL=http://localhost:5000
```

## 📊 Demo Credentials

For testing purposes, use these demo credentials:

- **Email**: admin@demo.com
- **Password**: password123

## 🏗️ Architecture

### Backend (Flask)
- **Framework**: Flask with SQLAlchemy ORM
- **Database**: SQLite (easily replaceable with PostgreSQL/MySQL)
- **Authentication**: JWT with refresh tokens
- **API Documentation**: RESTful endpoints with proper error handling

### Frontend (React)
- **Framework**: React 18 with React Router
- **UI Library**: Tailwind CSS + shadcn/ui components
- **Charts**: Recharts for data visualization
- **State Management**: React hooks and context

### Infrastructure
- **Reverse Proxy**: Nginx with rate limiting
- **Containerization**: Docker with multi-stage builds
- **Caching**: Redis (optional)
- **Monitoring**: Health check endpoints

## 📁 Project Structure

```
datalens/
├── datalens-backend/          # Flask backend
│   ├── src/
│   │   ├── models/           # Database models
│   │   ├── routes/           # API endpoints
│   │   ├── utils/            # Utility functions
│   │   └── main.py           # Application entry point
│   ├── requirements.txt      # Python dependencies
│   └── Dockerfile           # Backend container config
├── datalens-frontend/        # React frontend
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── pages/           # Page components
│   │   └── App.jsx          # Main app component
│   ├── package.json         # Node dependencies
│   └── Dockerfile          # Frontend container config
├── docker-compose.yml       # Multi-service orchestration
├── nginx.conf              # Reverse proxy config
└── README.md              # This file
```

## 🔌 API Endpoints

### Authentication
- `POST /api/auth/login` - User login
- `POST /api/auth/refresh` - Refresh JWT token
- `POST /api/auth/logout` - User logout

### Data Management
- `POST /api/data/upload/csv` - Upload CSV data
- `GET /api/data/records` - Get data records
- `DELETE /api/data/records/{id}` - Delete record

### Analytics
- `GET /api/analytics/summary` - Get analytics summary
- `GET /api/analytics/trends` - Get trend data
- `GET /api/analytics/categories` - Get category breakdown

### User Management
- `GET /api/users` - List users
- `POST /api/users` - Create user
- `PUT /api/users/{id}` - Update user
- `DELETE /api/users/{id}` - Delete user

### Health Check
- `GET /api/health` - Application health status

## 🧪 Testing

### Test Data
The application includes comprehensive test data:
- 10 tenant organizations
- 38 users across different roles
- 7,818 sales records
- Total test revenue: $12,703,976.56

### Running Tests
```bash
# Backend tests
cd datalens-backend
python -m pytest tests/

# Frontend tests
cd datalens-frontend
pnpm test
```

## 🚀 Deployment

### Production Deployment

1. **Environment Setup**
   ```bash
   # Update environment variables
   cp .env.example .env
   # Edit .env with production values
   ```

2. **Database Migration**
   ```bash
   # For production, use PostgreSQL
   # Update DATABASE_URL in environment
   ```

3. **SSL Configuration**
   ```bash
   # Add SSL certificates to ./ssl/ directory
   # Update nginx.conf for HTTPS
   ```

4. **Deploy with Docker**
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   ```

### Cloud Deployment Options

#### AWS
- **ECS**: Use provided Docker images
- **RDS**: PostgreSQL for production database
- **CloudFront**: CDN for frontend assets
- **ALB**: Application Load Balancer

#### Google Cloud
- **Cloud Run**: Serverless container deployment
- **Cloud SQL**: Managed PostgreSQL
- **Cloud CDN**: Global content delivery

#### Azure
- **Container Instances**: Simple container deployment
- **Azure Database**: Managed PostgreSQL
- **Azure CDN**: Content delivery network

## 🔒 Security Features

- JWT authentication with secure token handling
- Password hashing with Werkzeug
- CORS configuration for cross-origin requests
- Rate limiting on API endpoints
- Input validation and sanitization
- SQL injection prevention with ORM
- XSS protection headers

## 📈 Monitoring & Logging

- Health check endpoints for load balancers
- Application logging with configurable levels
- Error tracking and reporting
- Performance monitoring capabilities
- Database query optimization

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

For support and questions:
- Create an issue in the GitHub repository
- Check the documentation in the `/docs` folder
- Review the API documentation at `/api/docs` (when running)

## 🔄 Version History

- **v1.0.0** - Initial MVP release
  - Multi-tenant architecture
  - Real-time analytics dashboard
  - CSV data upload
  - Role-based access control
  - Docker deployment ready

---

**Built with ❤️ for modern data analytics**

