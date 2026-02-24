"""
Application configuration settings
"""

from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings"""
    
    # Project
    PROJECT_NAME: str = "Invoice Dashboard API"
    API_V1_PREFIX: str = "/api/v1"
    DEBUG: bool = True
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    ALGORITHM: str = "HS256"
    
    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",  # Vite dev server
        "http://localhost:3000",
        "http://127.0.0.1:5173",
    ]
    
    # Database
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/invoice_dashboard"
    
    # SAP Configuration
    SAP_HOST: str = os.getenv("SAP_HOST", "")
    SAP_SYSNR: str = os.getenv("SAP_SYSNR", "00")
    SAP_CLIENT: str = os.getenv("SAP_CLIENT", "100")
    SAP_USER: str = os.getenv("SAP_USER", "")
    SAP_PASSWORD: str = os.getenv("SAP_PASSWORD", "")
    SAP_LANG: str = os.getenv("SAP_LANG", "EN")
    
    # SAP OData (alternative)
    SAP_ODATA_BASE_URL: str = os.getenv("SAP_ODATA_BASE_URL", "")
    SAP_ODATA_USER: str = os.getenv("SAP_ODATA_USER", "")
    SAP_ODATA_PASSWORD: str = os.getenv("SAP_ODATA_PASSWORD", "")
    
    # Redis Cache (optional)
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379")
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
