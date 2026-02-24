"""
SAP Integration routes
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional, List
from datetime import datetime

from app.core.security import get_current_user
from app.connectors.sap_connector import SAPConnector

router = APIRouter(prefix="/sap")


@router.get("/connection/test")
async def test_sap_connection(current_user: dict = Depends(get_current_user)):
    """
    Test SAP connection status
    """
    connector = SAPConnector()
    status = await connector.test_connection()
    
    return {
        "status": "connected" if status else "disconnected",
        "timestamp": datetime.utcnow().isoformat(),
        "system": connector.get_system_info()
    }


@router.get("/invoices")
async def get_sap_invoices(
    company_code: str = Query(...),
    fiscal_year: int = Query(...),
    document_type: Optional[str] = Query(None),
    vendor: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=1000),
    current_user: dict = Depends(get_current_user)
):
    """
    Fetch invoices from SAP system
    """
    connector = SAPConnector()
    
    try:
        invoices = await connector.get_invoices(
            company_code=company_code,
            fiscal_year=fiscal_year,
            document_type=document_type,
            vendor=vendor,
            limit=limit
        )
        return {
            "source": "SAP",
            "count": len(invoices),
            "invoices": invoices
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"SAP Error: {str(e)}")


@router.get("/invoices/{document_number}")
async def get_sap_invoice_detail(
    document_number: str,
    company_code: str = Query(...),
    fiscal_year: int = Query(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Get detailed invoice information from SAP
    """
    connector = SAPConnector()
    
    try:
        invoice = await connector.get_invoice_detail(
            document_number=document_number,
            company_code=company_code,
            fiscal_year=fiscal_year
        )
        return invoice
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"SAP Error: {str(e)}")


@router.get("/vendors")
async def get_sap_vendors(
    company_code: str = Query(...),
    search: Optional[str] = Query(None),
    limit: int = Query(100),
    current_user: dict = Depends(get_current_user)
):
    """
    Get vendor master data from SAP
    """
    connector = SAPConnector()
    
    try:
        vendors = await connector.get_vendors(
            company_code=company_code,
            search=search,
            limit=limit
        )
        return {"vendors": vendors}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"SAP Error: {str(e)}")


@router.post("/invoices/sync")
async def sync_sap_invoices(
    company_code: str,
    date_from: str,
    date_to: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Sync invoices from SAP to local database
    """
    connector = SAPConnector()
    
    try:
        result = await connector.sync_invoices(
            company_code=company_code,
            date_from=date_from,
            date_to=date_to
        )
        return {
            "message": "Sync completed",
            "synced_count": result["count"],
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"SAP Sync Error: {str(e)}")


@router.get("/gl-accounts")
async def get_gl_accounts(
    company_code: str = Query(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Get GL accounts from SAP
    """
    # Mock GL accounts
    return {
        "accounts": [
            {"account": "610000", "description": "Raw Materials"},
            {"account": "620000", "description": "Operating Supplies"},
            {"account": "630000", "description": "Utilities"},
            {"account": "640000", "description": "Professional Services"},
            {"account": "650000", "description": "Travel & Entertainment"},
            {"account": "660000", "description": "Office Supplies"},
            {"account": "670000", "description": "Maintenance & Repairs"},
            {"account": "680000", "description": "Insurance"},
        ]
    }


@router.get("/cost-centers")
async def get_cost_centers(
    company_code: str = Query(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Get cost centers from SAP
    """
    return {
        "cost_centers": [
            {"id": "CC100", "description": "Administration"},
            {"id": "CC200", "description": "Sales"},
            {"id": "CC300", "description": "Marketing"},
            {"id": "CC400", "description": "IT"},
            {"id": "CC500", "description": "Operations"},
            {"id": "CC600", "description": "Finance"},
            {"id": "CC700", "description": "HR"},
        ]
    }
