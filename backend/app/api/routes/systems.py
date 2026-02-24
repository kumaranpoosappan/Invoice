"""
External Systems routes - Non-SAP integrations
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Body
from typing import Optional, Dict, Any
from datetime import datetime

from app.core.security import get_current_user
from app.connectors.rest_connector import RESTConnector

router = APIRouter(prefix="/systems")


@router.get("")
async def list_external_systems(current_user: dict = Depends(get_current_user)):
    """
    List all configured external systems
    """
    return {
        "systems": [
            {
                "id": "oracle_erp",
                "name": "Oracle ERP",
                "type": "REST",
                "status": "connected",
                "last_sync": datetime.utcnow().isoformat()
            },
            {
                "id": "dynamics_365",
                "name": "Microsoft Dynamics 365",
                "type": "REST",
                "status": "connected",
                "last_sync": datetime.utcnow().isoformat()
            },
            {
                "id": "quickbooks",
                "name": "QuickBooks",
                "type": "REST",
                "status": "disconnected",
                "last_sync": None
            },
            {
                "id": "sap_s4hana",
                "name": "SAP S/4HANA",
                "type": "OData",
                "status": "connected",
                "last_sync": datetime.utcnow().isoformat()
            }
        ]
    }


@router.get("/{system_id}/status")
async def get_system_status(
    system_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get connection status for a specific system
    """
    connector = RESTConnector(system_id)
    status = await connector.check_health()
    
    return {
        "system_id": system_id,
        "status": status,
        "timestamp": datetime.utcnow().isoformat()
    }


@router.post("/{system_id}/connect")
async def connect_system(
    system_id: str,
    config: Dict[str, Any] = Body(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Connect to an external system with provided configuration
    """
    connector = RESTConnector(system_id)
    
    try:
        result = await connector.connect(config)
        return {
            "message": f"Successfully connected to {system_id}",
            "status": "connected",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Connection failed: {str(e)}")


@router.get("/{system_id}/invoices")
async def get_system_invoices(
    system_id: str,
    limit: int = Query(100),
    offset: int = Query(0),
    current_user: dict = Depends(get_current_user)
):
    """
    Fetch invoices from an external system
    """
    connector = RESTConnector(system_id)
    
    try:
        invoices = await connector.fetch_invoices(limit=limit, offset=offset)
        return {
            "system_id": system_id,
            "count": len(invoices),
            "invoices": invoices
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch invoices: {str(e)}")


@router.post("/{system_id}/invoices")
async def post_invoice_to_system(
    system_id: str,
    invoice_data: Dict[str, Any] = Body(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Post an invoice to an external system
    """
    connector = RESTConnector(system_id)
    
    try:
        result = await connector.post_invoice(invoice_data)
        return {
            "message": "Invoice posted successfully",
            "system_id": system_id,
            "external_id": result.get("id"),
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to post invoice: {str(e)}")


@router.post("/{system_id}/sync")
async def sync_with_system(
    system_id: str,
    sync_options: Dict[str, Any] = Body(default={}),
    current_user: dict = Depends(get_current_user)
):
    """
    Synchronize data with an external system
    """
    connector = RESTConnector(system_id)
    
    try:
        result = await connector.sync(sync_options)
        return {
            "message": "Sync completed",
            "system_id": system_id,
            "synced_records": result.get("count", 0),
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Sync failed: {str(e)}")


@router.post("/{system_id}/webhook")
async def system_webhook(
    system_id: str,
    payload: Dict[str, Any] = Body(...)
):
    """
    Receive webhook events from external systems
    """
    # Process webhook payload
    event_type = payload.get("event_type", "unknown")
    
    # Log webhook event
    print(f"Webhook received from {system_id}: {event_type}")
    
    return {
        "message": "Webhook received",
        "event_type": event_type,
        "timestamp": datetime.utcnow().isoformat()
    }
