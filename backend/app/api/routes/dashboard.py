"""
Dashboard routes - KPIs, charts, statistics
"""

from fastapi import APIRouter, Depends, Query
from typing import Optional
from datetime import datetime, timedelta
import random

from app.core.security import get_current_user
from app.api.routes.invoices import MOCK_INVOICES

router = APIRouter(prefix="/dashboard")


@router.get("/summary")
async def get_dashboard_summary(current_user: dict = Depends(get_current_user)):
    """
    Get dashboard summary with key metrics (dynamic based on actual data)
    """
    # Calculate actual counts from MOCK_INVOICES
    total_invoices = len(MOCK_INVOICES)
    pending_invoices = len([inv for inv in MOCK_INVOICES if inv.get("status") == "pending"])
    approved_invoices = len([inv for inv in MOCK_INVOICES if inv.get("status") == "approved"])
    rejected_invoices = len([inv for inv in MOCK_INVOICES if inv.get("status") == "rejected"])
    draft_invoices = len([inv for inv in MOCK_INVOICES if inv.get("status") == "draft"])
    
    # Calculate amounts
    total_amount = sum(inv.get("total_amount", 0) for inv in MOCK_INVOICES)
    pending_amount = sum(inv.get("total_amount", 0) for inv in MOCK_INVOICES if inv.get("status") == "pending")
    approved_amount = sum(inv.get("total_amount", 0) for inv in MOCK_INVOICES if inv.get("status") == "approved")
    
    return {
        "total_invoices": total_invoices,
        "pending_invoices": pending_invoices,
        "approved_invoices": approved_invoices,
        "rejected_invoices": rejected_invoices,
        "draft_invoices": draft_invoices,
        "total_amount": round(total_amount, 2),
        "pending_amount": round(pending_amount, 2),
        "approved_amount": round(approved_amount, 2),
        "currency": "USD",
        "last_updated": datetime.utcnow().isoformat()
    }


@router.get("/kpis")
async def get_kpis(
    period: str = Query("month", enum=["week", "month", "quarter", "year"]),
    current_user: dict = Depends(get_current_user)
):
    """
    Get key performance indicators
    """
    return {
        "period": period,
        "kpis": [
            {
                "id": "processing_time",
                "label": "Avg Processing Time",
                "value": 2.5,
                "unit": "days",
                "trend": -15,
                "trend_direction": "down",
                "is_positive": True
            },
            {
                "id": "approval_rate",
                "label": "Approval Rate",
                "value": 94.2,
                "unit": "%",
                "trend": 3.5,
                "trend_direction": "up",
                "is_positive": True
            },
            {
                "id": "error_rate",
                "label": "Error Rate",
                "value": 2.1,
                "unit": "%",
                "trend": -0.5,
                "trend_direction": "down",
                "is_positive": True
            },
            {
                "id": "automation_rate",
                "label": "Automation Rate",
                "value": 78.5,
                "unit": "%",
                "trend": 5.2,
                "trend_direction": "up",
                "is_positive": True
            }
        ]
    }


@router.get("/charts/invoice-trend")
async def get_invoice_trend(
    period: str = Query("month", enum=["week", "month", "quarter", "year"]),
    current_user: dict = Depends(get_current_user)
):
    """
    Get invoice trend data for charts
    """
    # Generate sample data based on period
    if period == "week":
        labels = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        data_points = 7
    elif period == "month":
        labels = [f"Week {i+1}" for i in range(4)]
        data_points = 4
    elif period == "quarter":
        labels = ["Month 1", "Month 2", "Month 3"]
        data_points = 3
    else:  # year
        labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", 
                  "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        data_points = 12
    
    return {
        "period": period,
        "labels": labels,
        "datasets": [
            {
                "label": "Received",
                "data": [random.randint(50, 150) for _ in range(data_points)],
                "color": "#3b82f6"
            },
            {
                "label": "Processed",
                "data": [random.randint(40, 140) for _ in range(data_points)],
                "color": "#10b981"
            },
            {
                "label": "Pending",
                "data": [random.randint(5, 30) for _ in range(data_points)],
                "color": "#f59e0b"
            }
        ]
    }


@router.get("/charts/invoice-by-status")
async def get_invoice_by_status(current_user: dict = Depends(get_current_user)):
    """
    Get invoice distribution by status (for pie chart)
    """
    return {
        "data": [
            {"name": "Approved", "value": 1089, "color": "#10b981"},
            {"name": "Pending", "value": 87, "color": "#f59e0b"},
            {"name": "In Review", "value": 45, "color": "#3b82f6"},
            {"name": "Rejected", "value": 33, "color": "#ef4444"}
        ]
    }


@router.get("/charts/invoice-by-vendor")
async def get_invoice_by_vendor(
    limit: int = Query(10, ge=1, le=50),
    current_user: dict = Depends(get_current_user)
):
    """
    Get top vendors by invoice count
    """
    vendors = [
        {"name": "Acme Corp", "count": 156, "amount": 234567.00},
        {"name": "Global Supplies", "count": 134, "amount": 198234.50},
        {"name": "Tech Solutions", "count": 98, "amount": 456789.00},
        {"name": "Office Pro", "count": 87, "amount": 123456.00},
        {"name": "Industrial Co", "count": 76, "amount": 345678.00},
        {"name": "Service Plus", "count": 65, "amount": 87654.00},
        {"name": "Prime Vendors", "count": 54, "amount": 234567.00},
        {"name": "Quality Parts", "count": 43, "amount": 156789.00},
        {"name": "Fast Shipping", "count": 32, "amount": 98765.00},
        {"name": "Best Materials", "count": 21, "amount": 76543.00}
    ]
    
    return {"vendors": vendors[:limit]}


@router.get("/charts/amount-by-month")
async def get_amount_by_month(
    year: int = Query(2026),
    current_user: dict = Depends(get_current_user)
):
    """
    Get invoice amounts by month
    """
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    
    return {
        "year": year,
        "data": [
            {
                "month": month,
                "amount": random.randint(150000, 350000),
                "count": random.randint(80, 150)
            }
            for month in months
        ]
    }


@router.get("/recent-activity")
async def get_recent_activity(
    limit: int = Query(10, ge=1, le=50),
    current_user: dict = Depends(get_current_user)
):
    """
    Get recent invoice activities
    """
    activities = [
        {
            "id": 1,
            "type": "created",
            "invoice_number": "INV-2026-001234",
            "vendor": "Acme Corp",
            "amount": 12500.00,
            "user": "John Doe",
            "timestamp": (datetime.utcnow() - timedelta(minutes=15)).isoformat()
        },
        {
            "id": 2,
            "type": "approved",
            "invoice_number": "INV-2026-001233",
            "vendor": "Tech Solutions",
            "amount": 8750.00,
            "user": "Jane Smith",
            "timestamp": (datetime.utcnow() - timedelta(minutes=45)).isoformat()
        },
        {
            "id": 3,
            "type": "submitted",
            "invoice_number": "INV-2026-001232",
            "vendor": "Global Supplies",
            "amount": 15000.00,
            "user": "Bob Wilson",
            "timestamp": (datetime.utcnow() - timedelta(hours=1)).isoformat()
        },
        {
            "id": 4,
            "type": "rejected",
            "invoice_number": "INV-2026-001231",
            "vendor": "Office Pro",
            "amount": 3200.00,
            "user": "Alice Brown",
            "timestamp": (datetime.utcnow() - timedelta(hours=2)).isoformat()
        },
        {
            "id": 5,
            "type": "paid",
            "invoice_number": "INV-2026-001230",
            "vendor": "Industrial Co",
            "amount": 45000.00,
            "user": "System",
            "timestamp": (datetime.utcnow() - timedelta(hours=3)).isoformat()
        }
    ]
    
    return {"activities": activities[:limit]}
