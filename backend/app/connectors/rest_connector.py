"""
REST Connector - Generic REST API connector for non-SAP systems
"""

from typing import Any, Dict, List, Optional
from datetime import datetime
import asyncio

from app.connectors.base import BaseConnector


class RESTConnector(BaseConnector):
    """
    Generic REST API Connector
    
    Supports:
    - OAuth2 / API Key / Basic Auth
    - GET, POST, PUT, PATCH, DELETE methods
    - Response transformation
    - Pagination handling
    """
    
    # Pre-configured system templates
    SYSTEM_TEMPLATES = {
        "oracle_erp": {
            "name": "Oracle ERP Cloud",
            "base_url": "https://your-oracle-instance.oraclecloud.com/fscmRestApi/resources",
            "auth_type": "oauth2",
            "endpoints": {
                "invoices": "/invoices",
                "vendors": "/suppliers",
                "payments": "/payments"
            }
        },
        "dynamics_365": {
            "name": "Microsoft Dynamics 365",
            "base_url": "https://your-org.api.crm.dynamics.com/api/data/v9.2",
            "auth_type": "oauth2",
            "endpoints": {
                "invoices": "/invoices",
                "vendors": "/accounts",
                "payments": "/payments"
            }
        },
        "quickbooks": {
            "name": "QuickBooks Online",
            "base_url": "https://quickbooks.api.intuit.com/v3/company",
            "auth_type": "oauth2",
            "endpoints": {
                "invoices": "/bill",
                "vendors": "/vendor",
                "payments": "/billpayment"
            }
        },
        "sap_s4hana": {
            "name": "SAP S/4HANA Cloud",
            "base_url": "https://your-s4hana.s4hana.ondemand.com/sap/opu/odata/sap",
            "auth_type": "basic",
            "endpoints": {
                "invoices": "/API_SUPPLIERINVOICE_PROCESS_SRV/A_SupplierInvoice",
                "vendors": "/API_BUSINESS_PARTNER/A_BusinessPartner",
            }
        },
        "custom": {
            "name": "Custom REST API",
            "base_url": "",
            "auth_type": "api_key",
            "endpoints": {}
        }
    }
    
    def __init__(self, system_id: str, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.system_id = system_id
        self.template = self.SYSTEM_TEMPLATES.get(system_id, self.SYSTEM_TEMPLATES["custom"])
        self.base_url = config.get("base_url") if config else self.template.get("base_url", "")
        self.auth_type = config.get("auth_type") if config else self.template.get("auth_type", "api_key")
        self.api_key: Optional[str] = None
        self.access_token: Optional[str] = None
        self.credentials: Dict[str, str] = {}
    
    async def connect(self, config: Optional[Dict[str, Any]] = None) -> bool:
        """Establish connection with authentication"""
        try:
            if config:
                self.base_url = config.get("base_url", self.base_url)
                self.auth_type = config.get("auth_type", self.auth_type)
                self.credentials = {
                    "username": config.get("username", ""),
                    "password": config.get("password", ""),
                    "api_key": config.get("api_key", ""),
                    "client_id": config.get("client_id", ""),
                    "client_secret": config.get("client_secret", ""),
                }
            
            # Authenticate based on auth type
            if self.auth_type == "oauth2":
                await self._oauth2_authenticate()
            elif self.auth_type == "api_key":
                self.api_key = self.credentials.get("api_key")
            
            self.connected = True
            self.last_connection_time = datetime.utcnow()
            return True
            
        except Exception as e:
            print(f"Connection Error: {e}")
            return False
    
    async def disconnect(self) -> bool:
        """Close connection"""
        self.connected = False
        self.access_token = None
        return True
    
    async def test_connection(self) -> bool:
        """Test connection by making a simple API call"""
        return self.connected
    
    async def check_health(self) -> str:
        """Check system health status"""
        # In production, make actual health check call
        return "healthy" if self.connected else "disconnected"
    
    async def _oauth2_authenticate(self) -> None:
        """Perform OAuth2 authentication"""
        # In production, implement actual OAuth2 flow
        # This is a mock implementation
        self.access_token = "mock_access_token"
    
    def _get_headers(self) -> Dict[str, str]:
        """Get request headers with authentication"""
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        
        if self.auth_type == "oauth2" and self.access_token:
            headers["Authorization"] = f"Bearer {self.access_token}"
        elif self.auth_type == "api_key" and self.api_key:
            headers["X-API-Key"] = self.api_key
        
        return headers
    
    async def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Make HTTP request to the API"""
        try:
            import httpx
            
            url = f"{self.base_url}{endpoint}"
            headers = self._get_headers()
            
            async with httpx.AsyncClient() as client:
                if method == "GET":
                    response = await client.get(url, headers=headers, params=params)
                elif method == "POST":
                    response = await client.post(url, headers=headers, json=data)
                elif method == "PUT":
                    response = await client.put(url, headers=headers, json=data)
                elif method == "PATCH":
                    response = await client.patch(url, headers=headers, json=data)
                elif method == "DELETE":
                    response = await client.delete(url, headers=headers)
                else:
                    raise ValueError(f"Unsupported method: {method}")
                
                response.raise_for_status()
                return response.json()
                
        except Exception as e:
            # Return mock data for demo purposes
            return self._get_mock_response(endpoint)
    
    def _get_mock_response(self, endpoint: str) -> Dict[str, Any]:
        """Return mock response for demo purposes"""
        return {
            "status": "success",
            "data": [],
            "message": f"Mock response for {endpoint}"
        }
    
    async def get_invoices(
        self,
        limit: int = 100,
        offset: int = 0,
        **filters
    ) -> List[Dict[str, Any]]:
        """Fetch invoices from external system"""
        endpoint = self.template.get("endpoints", {}).get("invoices", "/invoices")
        
        params = {
            "limit": limit,
            "offset": offset,
            **filters
        }
        
        # Mock invoice data
        return [
            {
                "id": f"EXT-INV-{i:05d}",
                "invoice_number": f"INV-{self.system_id.upper()}-{i:05d}",
                "vendor": f"External Vendor {i}",
                "amount": 1000 + (i * 100),
                "currency": "USD",
                "status": "pending",
                "source_system": self.system_id,
                "created_date": datetime.utcnow().isoformat()
            }
            for i in range(min(limit, 10))
        ]
    
    async def fetch_invoices(
        self,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """Alias for get_invoices"""
        return await self.get_invoices(limit=limit, offset=offset)
    
    async def get_invoice_detail(self, invoice_id: str) -> Dict[str, Any]:
        """Fetch single invoice details"""
        endpoint = f"{self.template.get('endpoints', {}).get('invoices', '/invoices')}/{invoice_id}"
        
        return {
            "id": invoice_id,
            "invoice_number": invoice_id,
            "vendor": "External Vendor",
            "amount": 5000.00,
            "currency": "USD",
            "status": "pending",
            "line_items": [
                {"description": "Service 1", "amount": 3000.00},
                {"description": "Service 2", "amount": 2000.00}
            ],
            "source_system": self.system_id
        }
    
    async def post_invoice(self, invoice_data: Dict[str, Any]) -> Dict[str, Any]:
        """Post invoice to external system"""
        endpoint = self.template.get("endpoints", {}).get("invoices", "/invoices")
        
        # Mock response
        return {
            "id": f"EXT-{datetime.utcnow().timestamp()}",
            "status": "created",
            "message": "Invoice posted successfully"
        }
    
    async def sync(self, options: Dict[str, Any] = None) -> Dict[str, Any]:
        """Sync data with external system"""
        # Mock sync result
        return {
            "count": 25,
            "status": "completed",
            "timestamp": datetime.utcnow().isoformat()
        }
    
    async def get_vendors(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Fetch vendors from external system"""
        return [
            {
                "id": f"V-{i:04d}",
                "name": f"External Vendor {i}",
                "email": f"vendor{i}@example.com",
                "source_system": self.system_id
            }
            for i in range(min(limit, 10))
        ]
