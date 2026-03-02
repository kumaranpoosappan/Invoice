# Invoice Dashboard - Quick Reference Card

## 🚀 Quick Start Commands

```bash
# Start application
docker compose up -d

# Stop application
docker compose down

# View logs
docker compose logs -f

# Rebuild after code changes
docker compose up -d --build
```

## 🔗 URLs

| Service | URL |
|---------|-----|
| Frontend | http://localhost |
| Backend API | http://localhost:8000 |
| API Documentation | http://localhost:8000/docs |

## 🔑 Login Credentials

| User | Password | Role |
|------|----------|------|
| admin | admin123 | Admin |
| user | user123 | User |

## 📁 Project Structure

```
Invoice_dashboard/
├── frontend/          # React + TypeScript UI
│   ├── src/
│   │   ├── pages/     # Page components
│   │   ├── components/# Reusable components
│   │   ├── services/  # API calls
│   │   └── store/     # State management
│   └── Dockerfile
│
├── backend/           # FastAPI Python API
│   ├── app/
│   │   ├── api/routes/# API endpoints
│   │   ├── core/      # Config & security
│   │   ├── models/    # Data models
│   │   └── connectors/# SAP/REST connectors
│   └── Dockerfile
│
├── docker-compose.yml # Container orchestration
└── docs/              # Documentation
```

## 🛠️ Technology Stack

### Frontend
- **React 18** - UI Library
- **TypeScript** - Type Safety
- **Vite** - Build Tool
- **TailwindCSS** - Styling
- **Zustand** - State Management
- **TanStack Query** - Data Fetching
- **Recharts** - Charts

### Backend
- **FastAPI** - Web Framework
- **Python 3.11** - Language
- **Pydantic** - Data Validation
- **JWT** - Authentication
- **bcrypt** - Password Hashing

### Infrastructure
- **Docker** - Containerization
- **PostgreSQL** - Database
- **Redis** - Caching
- **Nginx** - Web Server

## 🔄 API Endpoints

### Authentication
```
POST /api/v1/auth/login     # Login
GET  /api/v1/auth/me        # Get current user
POST /api/v1/auth/register  # Register new user
```

### Dashboard
```
GET /api/v1/dashboard/summary    # Dashboard metrics
GET /api/v1/dashboard/charts     # Chart data
GET /api/v1/dashboard/activity   # Recent activity
```

### Invoices
```
GET    /api/v1/invoices          # List invoices
GET    /api/v1/invoices/{id}     # Get invoice
POST   /api/v1/invoices          # Create invoice
PUT    /api/v1/invoices/{id}     # Update invoice
DELETE /api/v1/invoices/{id}     # Delete invoice
```

### SAP Integration
```
GET  /api/v1/sap/test            # Test connection
GET  /api/v1/sap/invoices        # Get SAP invoices
POST /api/v1/sap/sync            # Sync invoices
```

## 🐳 Docker Commands

```bash
# Container management
docker compose ps              # List containers
docker compose restart backend # Restart service
docker compose down -v         # Stop & delete volumes

# Debugging
docker compose logs backend    # View backend logs
docker exec -it invoice_backend bash  # Shell into container

# Database access
docker exec -it invoice_db psql -U invoice_user -d invoice_db
```

## 📊 Data Flow

```
User → Browser → Nginx → React App
                           ↓
                    API Request (/api/v1/*)
                           ↓
                   Nginx Proxy → FastAPI
                           ↓
                   PostgreSQL / Redis
                           ↓
                   Response → React → UI Update
```

## 🔧 Development

### Frontend Development
```bash
cd frontend
npm install
npm run dev    # http://localhost:5173
```

### Backend Development
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## 📝 Environment Variables

### Backend (.env)
```
SECRET_KEY=your-secret-key
DATABASE_URL=postgresql://user:pass@db:5432/invoice_db
REDIS_URL=redis://redis:6379
SAP_HOST=your-sap-host
SAP_CLIENT=100
```

### Frontend (.env)
```
VITE_API_URL=/api/v1
```
