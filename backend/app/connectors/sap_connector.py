"""
SAP Connector - Connect to SAP systems via RFC or OData
"""

from typing import Any, Dict, List, Optional
from datetime import datetime
import asyncio

from app.connectors.base import BaseConnector
from app.core.config import settings


class SAPConnector(BaseConnector):
    """
    SAP System Connector
    
    Supports:
    - RFC/BAPI calls (requires pyrfc)
    - OData services
    - IDoc processing
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.connection = None
        self.connection_type = "odata"  # or "rfc"
        
        # SAP connection parameters
        self.sap_config = {
            "host": settings.SAP_HOST,
            "sysnr": settings.SAP_SYSNR,
            "client": settings.SAP_CLIENT,
            "user": settings.SAP_USER,
            "password": settings.SAP_PASSWORD,
            "lang": settings.SAP_LANG,
        }
        
        # OData configuration
        self.odata_config = {
            "base_url": settings.SAP_ODATA_BASE_URL,
            "user": settings.SAP_ODATA_USER,
            "password": settings.SAP_ODATA_PASSWORD,
        }
    
    async def connect(self) -> bool:
        """
        Establish connection to SAP system
        
        For RFC: Uses pyrfc library
        For OData: Uses httpx/aiohttp for async HTTP calls
        """
        try:
            if self.connection_type == "rfc":
                # RFC connection (uncomment when pyrfc is installed)
                # from pyrfc import Connection
                # self.connection = Connection(**self.sap_config)
                pass
            else:
                # OData - just validate config
                if self.odata_config["base_url"]:
                    self.connected = True
            
            self.last_connection_time = datetime.utcnow()
            return self.connected
        except Exception as e:
            print(f"SAP Connection Error: {e}")
            return False
    
    async def disconnect(self) -> bool:
        """Close SAP connection"""
        if self.connection:
            self.connection = None
        self.connected = False
        return True
    
    async def test_connection(self) -> bool:
        """Test SAP connection"""
        # In production, make actual test call
        # For demo, return mock status
        return True
    
    def get_system_info(self) -> Dict[str, Any]:
        """Get SAP system information"""
        return {
            "type": "SAP",
            "connection_type": self.connection_type,
            "host": self.sap_config.get("host", "not_configured"),
            "client": self.sap_config.get("client", ""),
            "language": self.sap_config.get("lang", "EN")
        }
    
    async def get_invoices(
        self,
        company_code: str,
        fiscal_year: int,
        document_type: Optional[str] = None,
        vendor: Optional[str] = None,
        limit: int = 100,
        **filters
    ) -> List[Dict[str, Any]]:
        """
        Fetch invoices from SAP
        
        Uses BAPI_INCOMINGINVOICE_GETLIST or equivalent
        """
        # Mock SAP invoice data
        invoices = []
        for i in range(min(limit, 20)):
            invoices.append({
                "document_number": f"51000{i:05d}",
                "company_code": company_code,
                "fiscal_year": fiscal_year,
                "document_type": document_type or "RE",
                "vendor_number": f"100{i:04d}",
                "vendor_name": f"Vendor {i+1}",
                "posting_date": "2026-02-15",
                "document_date": "2026-02-10",
                "amount": 1000 + (i * 500),
                "currency": "USD",
                "status": "posted",
                "payment_terms": "NT30",
                "reference": f"REF-{i:06d}",
                "source": "SAP"
            })
        
        return invoices
    
    async def get_invoice_detail(
        self,
        document_number: str,
        company_code: str,
        fiscal_year: int
    ) -> Dict[str, Any]:
        """
        Get detailed invoice from SAP
        
        Uses BAPI_INCOMINGINVOICE_GETDETAIL or equivalent
        """
        return {
            "document_number": document_number,
            "company_code": company_code,
            "fiscal_year": fiscal_year,
            "document_type": "RE",
            "vendor_number": "1000001",
            "vendor_name": "Acme Corporation",
            "posting_date": "2026-02-15",
            "document_date": "2026-02-10",
            "baseline_date": "2026-02-10",
            "amount": 15000.00,
            "tax_amount": 1500.00,
            "total_amount": 16500.00,
            "currency": "USD",
            "payment_terms": "NT30",
            "payment_method": "T",
            "status": "posted",
            "header_text": "Monthly supplies invoice",
            "line_items": [
                {
                    "item_number": "001",
                    "gl_account": "610000",
                    "cost_center": "1000",
                    "amount": 10000.00,
                    "tax_code": "V1",
                    "text": "Raw materials"
                },
                {
                    "item_number": "002",
                    "gl_account": "620000",
                    "cost_center": "1000",
                    "amount": 5000.00,
                    "tax_code": "V1",
                    "text": "Operating supplies"
                }
            ],
            "workflow": {
                "status": "approved",
                "current_approver": None,
                "approval_date": "2026-02-16"
            }
        }
    
    async def get_vendors(
        self,
        company_code: str,
        search: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get vendor master data from SAP
        
        Uses BAPI_VENDOR_GETLIST or equivalent
        """
        vendors = [
            {"vendor_number": "1000001", "name": "Acme Corporation", "city": "New York", "country": "US"},
            {"vendor_number": "1000002", "name": "Global Supplies Inc", "city": "Chicago", "country": "US"},
            {"vendor_number": "1000003", "name": "Tech Solutions Ltd", "city": "San Francisco", "country": "US"},
            {"vendor_number": "1000004", "name": "Office Pro Services", "city": "Boston", "country": "US"},
            {"vendor_number": "1000005", "name": "Industrial Partners", "city": "Houston", "country": "US"},
        ]
        
        if search:
            vendors = [v for v in vendors if search.lower() in v["name"].lower()]
        
        return vendors[:limit]
    
    async def sync_invoices(
        self,
        company_code: str,
        date_from: str,
        date_to: str
    ) -> Dict[str, Any]:
        """
        Sync invoices from SAP to local database
        """
        # In production, fetch from SAP and save to local DB
        # For demo, return mock result
        return {
            "count": 50,
            "company_code": company_code,
            "date_range": f"{date_from} to {date_to}",
            "status": "completed"
        }
    
    async def call_bapi(
        self,
        bapi_name: str,
        parameters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generic BAPI call wrapper
        
        Example BAPIs for invoice processing:
        - BAPI_INCOMINGINVOICE_CREATE
        - BAPI_INCOMINGINVOICE_CHANGE
        - BAPI_INCOMINGINVOICE_GETLIST
        - BAPI_INCOMINGINVOICE_GETDETAIL
        """
        try:
            # In production with pyrfc:
            # result = self.connection.call(bapi_name, **parameters)
            # return result
            
            # Mock response
            return {
                "bapi": bapi_name,
                "status": "success",
                "message": "BAPI call simulated",
                "return": []
            }
        except Exception as e:
            return {
                "bapi": bapi_name,
                "status": "error",
                "message": str(e)
            }
    
    async def call_odata(
        self,
        entity_set: str,
        method: str = "GET",
        filters: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generic OData service call
        
        Example OData services:
        - /sap/opu/odata/sap/API_SUPPLIERINVOICE_PROCESS_SRV
        - /sap/opu/odata/sap/API_BUSINESS_PARTNER
        """
        try:
            import httpx
            
            base_url = self.odata_config["base_url"]
            url = f"{base_url}/{entity_set}"
            
            # Build query parameters
            params = {}
            if filters:
                filter_parts = [f"{k} eq '{v}'" for k, v in filters.items()]
                params["$filter"] = " and ".join(filter_parts)
            
            async with httpx.AsyncClient() as client:
                auth = (self.odata_config["user"], self.odata_config["password"])
                
                if method == "GET":
                    response = await client.get(url, params=params, auth=auth)
                elif method == "POST":
                    response = await client.post(url, json=data, auth=auth)
                elif method == "PATCH":
                    response = await client.patch(url, json=data, auth=auth)
                elif method == "DELETE":
                    response = await client.delete(url, auth=auth)
                else:
                    raise ValueError(f"Unsupported method: {method}")
                
                response.raise_for_status()
                return response.json()
                
        except Exception as e:
            return {
                "error": True,
                "message": str(e)
            }
