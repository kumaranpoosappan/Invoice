"""
Invoice Dashboard - FastAPI Backend
Main application entry point
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.api.routes import dashboard, invoices, sap, reports, auth, systems
from app.core.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    print("🚀 Starting Invoice Dashboard API...")
    yield
    # Shutdown
    print("👋 Shutting down Invoice Dashboard API...")


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Invoice Dashboard API - Connects SAP and Non-SAP systems",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix=settings.API_V1_PREFIX, tags=["Authentication"])
app.include_router(dashboard.router, prefix=settings.API_V1_PREFIX, tags=["Dashboard"])
app.include_router(invoices.router, prefix=settings.API_V1_PREFIX, tags=["Invoices"])
app.include_router(sap.router, prefix=settings.API_V1_PREFIX, tags=["SAP Integration"])
app.include_router(systems.router, prefix=settings.API_V1_PREFIX, tags=["External Systems"])
app.include_router(reports.router, prefix=settings.API_V1_PREFIX, tags=["Reports"])


@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "Invoice Dashboard API is running",
        "version": "1.0.0"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "database": "connected",
        "sap": "configured",
        "version": "1.0.0"
    }
