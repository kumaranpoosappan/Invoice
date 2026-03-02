# Invoice Dashboard - Complete Project Tutorial

## 📚 Table of Contents
1. [Project Overview](#project-overview)
2. [Architecture Diagram](#architecture-diagram)
3. [Frontend Explained](#frontend-explained)
4. [Backend Explained](#backend-explained)
5. [Docker Explained](#docker-explained)
6. [How Everything Works Together](#how-everything-works-together)
7. [Step-by-Step Code Walkthrough](#step-by-step-code-walkthrough)

---

## 🎯 Project Overview

### What is this project?
This is a **modern Invoice Dashboard** that connects to SAP and Non-SAP systems to manage invoices. It provides:
- User authentication (login/logout)
- Dashboard with charts and metrics
- Invoice management (list, view, filter)
- Multi-system integration (SAP, Oracle, Dynamics 365, QuickBooks)
- Report generation

### Technology Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| Frontend | React + TypeScript + Vite | User Interface |
| Styling | TailwindCSS | Modern, responsive design |
| State Management | Zustand | Store user authentication state |
| Data Fetching | TanStack Query | API calls with caching |
| Backend | FastAPI (Python) | REST API server |
| Database | PostgreSQL | Persistent data storage |
| Cache | Redis | Fast data caching |
| Containerization | Docker | Consistent deployment |

---

## 🏗️ Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER'S BROWSER                          │
│                     (http://localhost:80)                        │
└─────────────────────────────┬───────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    DOCKER COMPOSE NETWORK                        │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                    NGINX (Frontend)                      │    │
│  │                     Port: 80                             │    │
│  │  ┌─────────────────────────────────────────────────┐    │    │
│  │  │          React + Vite Application               │    │    │
│  │  │  • LoginPage      • DashboardPage               │    │    │
│  │  │  • InvoicesPage   • ReportsPage                 │    │    │
│  │  │  • SystemsPage    • SettingsPage                │    │    │
│  │  └─────────────────────────────────────────────────┘    │    │
│  └─────────────────────────┬───────────────────────────────┘    │
│                            │ API Calls (/api/v1/*)              │
│                            ▼                                     │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                 FastAPI Backend                          │    │
│  │                   Port: 8000                             │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │    │
│  │  │ Auth Routes  │  │Invoice Routes│  │ SAP Routes   │   │    │
│  │  │ /auth/login  │  │ /invoices    │  │ /sap/test    │   │    │
│  │  │ /auth/me     │  │ /invoices/:id│  │ /sap/invoices│   │    │
│  │  └──────────────┘  └──────────────┘  └──────────────┘   │    │
│  │  ┌──────────────────────────────────────────────────┐   │    │
│  │  │              Connectors Layer                     │   │    │
│  │  │  • SAPConnector (RFC/OData)                      │   │    │
│  │  │  • RESTConnector (Oracle, Dynamics, QuickBooks)  │   │    │
│  │  └──────────────────────────────────────────────────┘   │    │
│  └─────────────────────────┬───────────────────────────────┘    │
│                            │                                     │
│            ┌───────────────┴───────────────┐                    │
│            ▼                               ▼                    │
│  ┌──────────────────┐           ┌──────────────────┐            │
│  │   PostgreSQL     │           │      Redis       │            │
│  │   Port: 5432     │           │   Port: 6379     │            │
│  │   (Database)     │           │   (Cache)        │            │
│  └──────────────────┘           └──────────────────┘            │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🎨 Frontend Explained

### What is the Frontend?
The frontend is the **User Interface (UI)** - what users see and interact with in their browser.

### Technology Breakdown

#### 1. **React** (UI Library)
React is a JavaScript library for building user interfaces using **components**.

```tsx
// Example: A simple React component
function WelcomeMessage({ name }) {
  return <h1>Hello, {name}!</h1>;
}
```

**Why React?**
- Component-based: Build reusable UI pieces
- Virtual DOM: Fast updates without full page reload
- Large ecosystem: Many libraries available

#### 2. **TypeScript** (Type Safety)
TypeScript adds types to JavaScript, catching errors before runtime.

```typescript
// Without TypeScript (JavaScript) - Error found at runtime
function addNumbers(a, b) {
  return a + b;
}
addNumbers("5", 10); // Returns "510" - Bug!

// With TypeScript - Error found at compile time
function addNumbers(a: number, b: number): number {
  return a + b;
}
addNumbers("5", 10); // ❌ Error: Argument of type 'string' is not assignable
```

#### 3. **Vite** (Build Tool)
Vite is a modern build tool that:
- Provides instant Hot Module Replacement (HMR)
- Builds optimized production bundles
- Much faster than older tools like Webpack

#### 4. **TailwindCSS** (Styling)
Utility-first CSS framework for rapid UI development.

```tsx
// Traditional CSS
<button className="my-button">Click</button>
// .my-button { background: blue; padding: 10px; border-radius: 5px; }

// TailwindCSS - No separate CSS file needed!
<button className="bg-blue-500 px-4 py-2 rounded">Click</button>
```

#### 5. **Zustand** (State Management)
Lightweight state management for React.

```typescript
// store/authStore.ts - Manages user login state
import { create } from 'zustand';

const useAuthStore = create((set) => ({
  user: null,
  token: null,
  login: (user, token) => set({ user, token }),
  logout: () => set({ user: null, token: null }),
}));

// Usage in any component
const { user, login, logout } = useAuthStore();
```

#### 6. **TanStack Query** (Data Fetching)
Handles API calls with automatic caching, refetching, and loading states.

```typescript
// Without TanStack Query - Manual handling
const [data, setData] = useState(null);
const [loading, setLoading] = useState(true);
const [error, setError] = useState(null);

useEffect(() => {
  fetch('/api/invoices')
    .then(res => res.json())
    .then(data => { setData(data); setLoading(false); })
    .catch(err => { setError(err); setLoading(false); });
}, []);

// With TanStack Query - Much simpler!
const { data, isLoading, error } = useQuery({
  queryKey: ['invoices'],
  queryFn: () => fetch('/api/invoices').then(res => res.json())
});
```

### Frontend File Structure

```
frontend/
├── src/
│   ├── main.tsx              # Entry point - Renders App
│   ├── App.tsx               # Main component with routes
│   ├── index.css             # Global styles + Tailwind
│   │
│   ├── pages/                # Page components (one per route)
│   │   ├── LoginPage.tsx     # /login - User authentication
│   │   ├── DashboardPage.tsx # / - Main dashboard with charts
│   │   ├── InvoicesPage.tsx  # /invoices - Invoice list
│   │   ├── InvoiceDetailPage.tsx # /invoices/:id - Single invoice
│   │   ├── ReportsPage.tsx   # /reports - Generate reports
│   │   ├── SystemsPage.tsx   # /systems - Manage connections
│   │   └── SettingsPage.tsx  # /settings - User settings
│   │
│   ├── components/           # Reusable UI components
│   │   └── layout/
│   │       ├── Layout.tsx    # Page wrapper with sidebar
│   │       ├── Sidebar.tsx   # Navigation sidebar
│   │       └── Header.tsx    # Top header bar
│   │
│   ├── services/             # API communication
│   │   ├── api.ts            # Axios instance with interceptors
│   │   ├── authService.ts    # Login/logout API calls
│   │   ├── dashboardService.ts # Dashboard data API
│   │   └── invoiceService.ts # Invoice CRUD API
│   │
│   ├── store/                # State management
│   │   └── authStore.ts      # User authentication state
│   │
│   ├── types/                # TypeScript type definitions
│   │   └── index.ts          # Invoice, User, etc. types
│   │
│   └── lib/                  # Utility functions
│       └── utils.ts          # formatCurrency, formatDate, etc.
│
├── package.json              # Dependencies & scripts
├── vite.config.ts            # Vite configuration
├── tailwind.config.js        # Tailwind customization
└── tsconfig.json             # TypeScript configuration
```

### How a Page Works (Example: LoginPage)

```tsx
// src/pages/LoginPage.tsx

import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import { authService } from '../services/authService';

export default function LoginPage() {
  // 1. Local state for form inputs
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  
  // 2. Get login function from global store
  const { login } = useAuthStore();
  
  // 3. Navigation hook for redirecting
  const navigate = useNavigate();
  
  // 4. Form submit handler
  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      // 5. Call backend API
      const response = await authService.login(username, password);
      
      // 6. Store user in global state
      login(response.user, response.access_token);
      
      // 7. Redirect to dashboard
      navigate('/');
    } catch (err) {
      setError('Invalid username or password');
    }
  };
  
  // 8. Render the form
  return (
    <form onSubmit={handleSubmit}>
      <input 
        value={username} 
        onChange={(e) => setUsername(e.target.value)} 
      />
      <input 
        type="password"
        value={password} 
        onChange={(e) => setPassword(e.target.value)} 
      />
      <button type="submit">Login</button>
      {error && <p className="text-red-500">{error}</p>}
    </form>
  );
}
```

---

## ⚙️ Backend Explained

### What is the Backend?
The backend is the **server-side application** that:
- Processes requests from the frontend
- Connects to databases
- Handles business logic
- Integrates with external systems (SAP, Oracle, etc.)

### Technology: FastAPI (Python)

FastAPI is a modern Python web framework that's:
- **Fast**: High performance, on par with Node.js
- **Easy**: Intuitive code with automatic docs
- **Type Safe**: Uses Python type hints
- **Auto Docs**: Generates Swagger UI automatically

### Backend File Structure

```
backend/
├── app/
│   ├── main.py               # Entry point - Creates FastAPI app
│   │
│   ├── core/                 # Core configuration
│   │   ├── config.py         # Environment variables & settings
│   │   └── security.py       # JWT tokens, password hashing
│   │
│   ├── api/                  # API routes
│   │   └── routes/
│   │       ├── auth.py       # POST /auth/login, GET /auth/me
│   │       ├── dashboard.py  # GET /dashboard/summary
│   │       ├── invoices.py   # CRUD for invoices
│   │       ├── sap.py        # SAP integration endpoints
│   │       ├── systems.py    # External system management
│   │       └── reports.py    # Report generation
│   │
│   ├── models/               # Data models (Pydantic)
│   │   ├── auth.py           # User, Token models
│   │   └── invoice.py        # Invoice, InvoiceFilter models
│   │
│   └── connectors/           # External system connectors
│       ├── base.py           # Base connector class
│       ├── sap_connector.py  # SAP RFC/OData connection
│       └── rest_connector.py # Generic REST API connector
│
├── requirements.txt          # Python dependencies
├── Dockerfile                # Container build instructions
└── .env.example              # Environment variable template
```

### How an API Endpoint Works

```python
# backend/app/api/routes/auth.py

from fastapi import APIRouter, HTTPException
from app.core.security import verify_password, create_access_token

router = APIRouter(prefix="/auth")

# Mock database (replace with real DB in production)
fake_users_db = {
    "admin": {
        "username": "admin",
        "hashed_password": get_password_hash("admin123"),
        "role": "admin"
    }
}

@router.post("/login")
async def login(form_data: OAuth2PasswordRequestForm):
    """
    1. Receive username & password from frontend
    2. Look up user in database
    3. Verify password
    4. Generate JWT token
    5. Return token to frontend
    """
    
    # Step 2: Find user
    user = fake_users_db.get(form_data.username)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    # Step 3: Verify password
    if not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Wrong password")
    
    # Step 4: Create token
    token = create_access_token(data={"sub": user["username"]})
    
    # Step 5: Return response
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "username": user["username"],
            "role": user["role"]
        }
    }
```

### Request Flow

```
Frontend                    Backend                      Database
   │                           │                            │
   │  POST /api/v1/auth/login  │                            │
   │  {username, password}     │                            │
   │ ─────────────────────────>│                            │
   │                           │  Query user by username    │
   │                           │ ──────────────────────────>│
   │                           │                            │
   │                           │  Return user data          │
   │                           │ <──────────────────────────│
   │                           │                            │
   │                           │  Verify password           │
   │                           │  Generate JWT token        │
   │                           │                            │
   │  {access_token, user}     │                            │
   │ <─────────────────────────│                            │
   │                           │                            │
   │  Store token in Zustand   │                            │
   │  Redirect to Dashboard    │                            │
```

### JWT Authentication Explained

```
JWT = JSON Web Token

Structure: HEADER.PAYLOAD.SIGNATURE

Example:
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.    ← Header (algorithm)
eyJzdWIiOiJhZG1pbiIsImV4cCI6MTcwOTMxMjAwMH0.  ← Payload (user data)
SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c  ← Signature (verification)

How it works:
1. User logs in → Server creates JWT with user info
2. Frontend stores JWT in memory/localStorage
3. Every API request includes: Authorization: Bearer <token>
4. Server verifies token signature before processing request
```

---

## 🐳 Docker Explained

### What is Docker?
Docker is a **containerization platform** that packages applications with all their dependencies into isolated containers.

### Why Use Docker?

| Problem Without Docker | Solution With Docker |
|------------------------|----------------------|
| "It works on my machine!" | Same environment everywhere |
| Complex installation steps | One command: `docker compose up` |
| Dependency conflicts | Isolated containers |
| Different OS configurations | Consistent Linux containers |
| Manual server setup | Automated with Dockerfile |

### Docker Concepts

#### 1. **Image**
A read-only template with instructions for creating a container.
```
Think of it as: A "recipe" or "blueprint"
Example: python:3.11-slim, postgres:15-alpine, nginx:alpine
```

#### 2. **Container**
A running instance of an image.
```
Think of it as: A "running application" created from the recipe
Example: invoice_backend, invoice_frontend, invoice_db
```

#### 3. **Dockerfile**
Instructions to build a custom image.

```dockerfile
# backend/Dockerfile

# 1. Start from Python base image
FROM python:3.11-slim

# 2. Set working directory inside container
WORKDIR /app

# 3. Install system dependencies
RUN apt-get update && apt-get install -y gcc libpq-dev

# 4. Copy requirements file
COPY requirements.txt .

# 5. Install Python packages
RUN pip install --no-cache-dir -r requirements.txt

# 6. Copy application code
COPY ./app ./app

# 7. Command to run when container starts
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### 4. **Docker Compose**
Tool for defining multi-container applications.

```yaml
# docker-compose.yml

version: '3.8'

services:
  # PostgreSQL Database
  db:
    image: postgres:15-alpine      # Use official PostgreSQL image
    environment:
      POSTGRES_DB: invoice_db      # Database name
      POSTGRES_USER: invoice_user  # Database user
      POSTGRES_PASSWORD: secret    # Database password
    volumes:
      - postgres_data:/var/lib/postgresql/data  # Persist data
    ports:
      - "5432:5432"                # Expose port
  
  # Redis Cache
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
  
  # FastAPI Backend
  backend:
    build: ./backend               # Build from Dockerfile
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://invoice_user:secret@db:5432/invoice_db
    depends_on:
      db:
        condition: service_healthy # Wait for DB to be ready
  
  # React Frontend
  frontend:
    build: ./frontend
    ports:
      - "80:80"
    depends_on:
      - backend

# Named volumes for data persistence
volumes:
  postgres_data:    # Database files survive container restarts
  redis_data:       # Cache data
```

### Docker Commands

```bash
# Build and start all services
docker compose up -d --build

# View running containers
docker compose ps

# View logs
docker compose logs -f              # All services
docker compose logs backend         # Specific service

# Stop all services
docker compose down

# Stop and remove volumes (⚠️ deletes data)
docker compose down -v

# Restart a specific service
docker compose restart backend

# Execute command in container
docker exec -it invoice_backend bash
docker exec -it invoice_db psql -U invoice_user -d invoice_db
```

### Container Network

Docker Compose creates a private network where containers can communicate:

```
┌─────────────────────────────────────────────────┐
│           Docker Network: invoice_dashboard     │
│                                                 │
│  ┌─────────┐    ┌─────────┐    ┌─────────┐    │
│  │ frontend│    │ backend │    │   db    │    │
│  │  :80    │───>│  :8000  │───>│  :5432  │    │
│  └─────────┘    └─────────┘    └─────────┘    │
│                      │                         │
│                      ▼                         │
│                ┌─────────┐                     │
│                │  redis  │                     │
│                │  :6379  │                     │
│                └─────────┘                     │
└─────────────────────────────────────────────────┘
        │
        │ Exposed to host machine
        ▼
   localhost:80    (Frontend)
   localhost:8000  (Backend API)
   localhost:5432  (Database)
   localhost:6379  (Redis)
```

---

## 🔄 How Everything Works Together

### Complete Request Flow: User Login

```
┌──────────────────────────────────────────────────────────────────┐
│ STEP 1: User opens http://localhost                              │
└──────────────────────────────────────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────────────────────────────┐
│ STEP 2: Browser requests page from NGINX (frontend container)   │
│         NGINX serves React app (index.html + JS bundles)        │
└──────────────────────────────────────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────────────────────────────┐
│ STEP 3: React app loads in browser                              │
│         - Checks authStore for existing token                    │
│         - No token found → Shows LoginPage                       │
└──────────────────────────────────────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────────────────────────────┐
│ STEP 4: User enters credentials and clicks "Login"              │
│         - username: admin                                        │
│         - password: admin123                                     │
└──────────────────────────────────────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────────────────────────────┐
│ STEP 5: React calls authService.login()                         │
│         POST http://localhost/api/v1/auth/login                  │
│         Body: { username: "admin", password: "admin123" }        │
└──────────────────────────────────────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────────────────────────────┐
│ STEP 6: NGINX proxies request to backend container              │
│         /api/v1/* → http://backend:8000/api/v1/*                │
└──────────────────────────────────────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────────────────────────────┐
│ STEP 7: FastAPI receives request                                │
│         - Routes to auth.py → login() function                  │
│         - Looks up user in database                              │
│         - Verifies password with bcrypt                          │
│         - Generates JWT token                                    │
└──────────────────────────────────────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────────────────────────────┐
│ STEP 8: Backend returns response                                │
│         {                                                        │
│           "access_token": "eyJhbGc...",                         │
│           "token_type": "bearer",                                │
│           "user": { "username": "admin", "role": "admin" }      │
│         }                                                        │
└──────────────────────────────────────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────────────────────────────┐
│ STEP 9: React receives response                                 │
│         - Stores token in Zustand authStore                      │
│         - Stores token in localStorage (persistence)             │
│         - Navigates to DashboardPage                             │
└──────────────────────────────────────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────────────────────────────┐
│ STEP 10: Dashboard loads                                        │
│          - TanStack Query fetches /api/v1/dashboard/summary     │
│          - Request includes: Authorization: Bearer <token>       │
│          - Backend verifies token, returns dashboard data        │
│          - React renders charts and metrics                      │
└──────────────────────────────────────────────────────────────────┘
```

---

## 📝 Step-by-Step Code Walkthrough

### 1. Starting the Application

```bash
# Command
docker compose up -d

# What happens:
# 1. Docker reads docker-compose.yml
# 2. Pulls/builds images for each service
# 3. Creates a network for containers
# 4. Starts containers in dependency order:
#    - db (PostgreSQL) starts first
#    - redis starts
#    - backend waits for db to be healthy, then starts
#    - frontend starts last
```

### 2. Frontend Entry Point

```tsx
// frontend/src/main.tsx
import React from 'react'
import ReactDOM from 'react-dom/client'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import App from './App'
import './index.css'

// Create TanStack Query client for data fetching
const queryClient = new QueryClient()

// Render the app into the root DOM element
ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <QueryClientProvider client={queryClient}>
      <App />
    </QueryClientProvider>
  </React.StrictMode>
)
```

### 3. App Router

```tsx
// frontend/src/App.tsx
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './store/authStore'
import Layout from './components/layout/Layout'
import LoginPage from './pages/LoginPage'
import DashboardPage from './pages/DashboardPage'

function App() {
  const { isAuthenticated } = useAuthStore()
  
  return (
    <BrowserRouter>
      <Routes>
        {/* Public route */}
        <Route path="/login" element={<LoginPage />} />
        
        {/* Protected routes - require authentication */}
        <Route path="/" element={
          isAuthenticated ? <Layout /> : <Navigate to="/login" />
        }>
          <Route index element={<DashboardPage />} />
          <Route path="invoices" element={<InvoicesPage />} />
          {/* ... more routes */}
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
```

### 4. API Service Layer

```typescript
// frontend/src/services/api.ts
import axios from 'axios'
import { useAuthStore } from '../store/authStore'

// Create axios instance with base URL
const api = axios.create({
  baseURL: '/api/v1',
  headers: { 'Content-Type': 'application/json' }
})

// Add token to every request
api.interceptors.request.use((config) => {
  const token = useAuthStore.getState().token
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Handle 401 errors (token expired)
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      useAuthStore.getState().logout()
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export default api
```

### 5. Backend Entry Point

```python
# backend/app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import auth, dashboard, invoices, sap, reports, systems

# Create FastAPI application
app = FastAPI(
    title="Invoice Dashboard API",
    description="API for managing invoices from SAP and Non-SAP systems",
    version="1.0.0"
)

# Allow frontend to call backend (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register route modules
app.include_router(auth.router, prefix="/api/v1", tags=["Authentication"])
app.include_router(dashboard.router, prefix="/api/v1", tags=["Dashboard"])
app.include_router(invoices.router, prefix="/api/v1", tags=["Invoices"])
app.include_router(sap.router, prefix="/api/v1", tags=["SAP Integration"])
app.include_router(systems.router, prefix="/api/v1", tags=["Systems"])
app.include_router(reports.router, prefix="/api/v1", tags=["Reports"])

@app.get("/health")
def health_check():
    return {"status": "healthy"}
```

---

## 🎓 Summary

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Frontend** | React + TypeScript | User interface in browser |
| **Styling** | TailwindCSS | Beautiful, responsive design |
| **State** | Zustand | Store user login state |
| **Data Fetching** | TanStack Query | API calls with caching |
| **Backend** | FastAPI (Python) | REST API server |
| **Auth** | JWT + bcrypt | Secure authentication |
| **Database** | PostgreSQL | Store persistent data |
| **Cache** | Redis | Fast data caching |
| **Container** | Docker | Package & deploy consistently |
| **Orchestration** | Docker Compose | Run all services together |

### Key Takeaways

1. **Separation of Concerns**: Frontend handles UI, Backend handles logic
2. **API-Driven**: Frontend and Backend communicate via REST API
3. **Token-Based Auth**: JWT tokens for secure, stateless authentication
4. **Containerization**: Docker ensures consistent environments
5. **Type Safety**: TypeScript (frontend) and Pydantic (backend) catch errors early

---

## 🚀 Next Steps

1. **Add a real database**: Replace mock data with PostgreSQL tables
2. **Implement SAP connection**: Configure real SAP RFC credentials
3. **Add more features**: Invoice creation, approval workflows
4. **Deploy to cloud**: AWS, Azure, or GCP using Docker images
5. **Add tests**: Unit tests for backend, component tests for frontend

---

*Tutorial created for Invoice Dashboard Project*
*Last updated: March 2026*
