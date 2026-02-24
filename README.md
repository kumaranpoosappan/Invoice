# Invoice Dashboard

A modern, full-stack invoice management dashboard that connects to SAP and Non-SAP systems via REST APIs.

![Dashboard Preview](docs/dashboard-preview.png)

## 🚀 Features

- **Dashboard Overview** - KPIs, charts, and real-time statistics
- **Invoice Management** - Create, view, approve, reject invoices
- **SAP Integration** - Connect via RFC/BAPI or OData services
- **Non-SAP Integration** - Generic REST API connectors for external systems
- **Reports & Export** - Generate and export reports in CSV, PDF, Excel
- **User Authentication** - JWT-based authentication with role management
- **Responsive Design** - Works on desktop, tablet, and mobile

## 🛠️ Tech Stack

### Frontend
- **React 18** with TypeScript
- **Vite** for fast development and builds
- **TailwindCSS** for styling
- **TanStack Query** for data fetching
- **Zustand** for state management
- **Recharts** for interactive charts
- **React Router** for navigation

### Backend
- **FastAPI** (Python 3.11+)
- **Pydantic** for data validation
- **JWT** for authentication
- **httpx** for async HTTP requests
- **PostgreSQL** for database (optional)
- **Redis** for caching (optional)

## 📁 Project Structure

```
Invoice_dashboard/
├── frontend/                # React + Vite application
│   ├── src/
│   │   ├── components/      # Reusable UI components
│   │   ├── pages/           # Page components
│   │   ├── services/        # API service layer
│   │   ├── store/           # State management
│   │   ├── types/           # TypeScript types
│   │   ├── lib/             # Utility functions
│   │   ├── App.tsx          # Main app component
│   │   └── main.tsx         # Entry point
│   ├── package.json
│   └── vite.config.ts
│
├── backend/                 # FastAPI application
│   ├── app/
│   │   ├── api/routes/      # API route handlers
│   │   ├── connectors/      # SAP & REST connectors
│   │   ├── models/          # Pydantic models
│   │   ├── core/            # Config, security
│   │   └── main.py          # FastAPI app entry
│   ├── requirements.txt
│   └── Dockerfile
│
├── docker-compose.yml       # Container orchestration
└── README.md
```

## 🚀 Quick Start

### Prerequisites
- Node.js 18+ (for frontend)
- Python 3.11+ (for backend)
- Docker & Docker Compose (optional)

### Option 1: Using Docker (Recommended)

```bash
# Clone the repository
cd Invoice_dashboard

# Start all services
docker-compose up -d

# Access the application
# Frontend: http://localhost:5173 (dev) or http://localhost (production)
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Option 2: Manual Setup

#### Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env
# Edit .env with your configuration

# Run the server
uvicorn app.main:app --reload --port 8000
```

#### Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

## 🔑 Demo Credentials

| Role  | Username | Password  |
|-------|----------|-----------|
| Admin | admin    | admin123  |
| User  | user     | user123   |

## 📡 API Documentation

Once the backend is running, access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/api/v1/openapi.json

### Main API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/auth/login` | POST | User authentication |
| `/api/v1/dashboard/summary` | GET | Dashboard summary |
| `/api/v1/dashboard/kpis` | GET | Key performance indicators |
| `/api/v1/invoices` | GET | List invoices (paginated) |
| `/api/v1/invoices/{id}` | GET | Get invoice details |
| `/api/v1/invoices/{id}/approve` | POST | Approve invoice |
| `/api/v1/invoices/{id}/reject` | POST | Reject invoice |
| `/api/v1/sap/invoices` | GET | Fetch invoices from SAP |
| `/api/v1/systems` | GET | List connected systems |
| `/api/v1/reports` | GET | List available reports |

## 🔌 SAP Integration

### RFC Connection (On-premise SAP)

Configure SAP RFC connection in `.env`:

```env
SAP_HOST=your-sap-server.example.com
SAP_SYSNR=00
SAP_CLIENT=100
SAP_USER=your_user
SAP_PASSWORD=your_password
SAP_LANG=EN
```

Requires SAP NetWeaver RFC SDK installed.

### OData Services (SAP Cloud)

Configure OData connection in `.env`:

```env
SAP_ODATA_BASE_URL=https://your-sap-server.example.com/sap/opu/odata/sap
SAP_ODATA_USER=odata_user
SAP_ODATA_PASSWORD=odata_password
```

### Supported SAP BAPIs/Services

- `BAPI_INCOMINGINVOICE_GETLIST` - List invoices
- `BAPI_INCOMINGINVOICE_GETDETAIL` - Invoice details
- `BAPI_INCOMINGINVOICE_CREATE` - Create invoice
- `API_SUPPLIERINVOICE_PROCESS_SRV` - OData service
- `API_BUSINESS_PARTNER` - Vendor master data

## 🔗 Non-SAP Integrations

The REST connector supports:

- **Oracle ERP Cloud**
- **Microsoft Dynamics 365**
- **QuickBooks Online**
- **Custom REST APIs**

Configure in the Systems page or via API.

## 📊 Reports

Available reports:
- Invoice Summary Report
- Vendor Analysis Report
- Invoice Aging Report
- Payment Forecast Report
- Approval Status Report

Export formats: CSV, Excel, PDF

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

## 🚢 Production Deployment

### Using Docker

```bash
# Build and run production containers
docker-compose -f docker-compose.yml up -d --build
```

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | JWT secret key | Change in production! |
| `DATABASE_URL` | PostgreSQL connection URL | - |
| `REDIS_URL` | Redis connection URL | - |
| `DEBUG` | Enable debug mode | false |

## 📝 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## 📧 Support

For questions or issues, please open a GitHub issue.
