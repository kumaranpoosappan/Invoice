"""
Reports routes - Generate and export reports
"""

from fastapi import APIRouter, Depends, Query, HTTPException
from fastapi.responses import StreamingResponse
from typing import Optional
from datetime import datetime, timedelta
import io
import csv
import json

from app.core.security import get_current_user

router = APIRouter(prefix="/reports")


@router.get("")
async def list_reports(current_user: dict = Depends(get_current_user)):
    """
    List available reports
    """
    return {
        "reports": [
            {
                "id": "invoice_summary",
                "name": "Invoice Summary Report",
                "description": "Summary of all invoices with totals and statistics",
                "formats": ["pdf", "excel", "csv"]
            },
            {
                "id": "vendor_analysis",
                "name": "Vendor Analysis Report",
                "description": "Detailed analysis of vendor invoices and payments",
                "formats": ["pdf", "excel", "csv"]
            },
            {
                "id": "aging_report",
                "name": "Invoice Aging Report",
                "description": "Invoices grouped by aging buckets",
                "formats": ["pdf", "excel", "csv"]
            },
            {
                "id": "payment_forecast",
                "name": "Payment Forecast Report",
                "description": "Upcoming payment obligations",
                "formats": ["pdf", "excel"]
            },
            {
                "id": "approval_status",
                "name": "Approval Status Report",
                "description": "Invoice approval workflow status",
                "formats": ["pdf", "excel", "csv"]
            }
        ]
    }


@router.get("/invoice-summary")
async def get_invoice_summary_report(
    date_from: Optional[str] = Query(None),
    date_to: Optional[str] = Query(None),
    vendor: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """
    Generate invoice summary report data
    """
    return {
        "report_name": "Invoice Summary Report",
        "generated_at": datetime.utcnow().isoformat(),
        "parameters": {
            "date_from": date_from,
            "date_to": date_to,
            "vendor": vendor,
            "status": status
        },
        "summary": {
            "total_invoices": 1254,
            "total_amount": 2456789.50,
            "average_amount": 1959.32,
            "by_status": {
                "approved": {"count": 1089, "amount": 2234567.50},
                "pending": {"count": 87, "amount": 156234.00},
                "rejected": {"count": 78, "amount": 65988.00}
            }
        },
        "data": [
            {
                "invoice_number": "INV-2026-001234",
                "vendor": "Acme Corp",
                "amount": 12500.00,
                "status": "approved",
                "date": "2026-02-15"
            },
            {
                "invoice_number": "INV-2026-001235",
                "vendor": "Tech Solutions",
                "amount": 8750.00,
                "status": "pending",
                "date": "2026-02-16"
            }
        ]
    }


@router.get("/aging")
async def get_aging_report(
    as_of_date: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """
    Generate invoice aging report
    """
    return {
        "report_name": "Invoice Aging Report",
        "as_of_date": as_of_date or datetime.utcnow().date().isoformat(),
        "generated_at": datetime.utcnow().isoformat(),
        "aging_buckets": [
            {
                "bucket": "Current (0-30 days)",
                "count": 45,
                "amount": 234567.00,
                "percentage": 35.5
            },
            {
                "bucket": "31-60 days",
                "count": 28,
                "amount": 156789.00,
                "percentage": 23.7
            },
            {
                "bucket": "61-90 days",
                "count": 15,
                "amount": 98765.00,
                "percentage": 14.9
            },
            {
                "bucket": "Over 90 days",
                "count": 8,
                "amount": 45678.00,
                "percentage": 6.9
            }
        ],
        "total": {
            "count": 96,
            "amount": 535799.00
        }
    }


@router.get("/vendor-analysis")
async def get_vendor_analysis_report(
    date_from: Optional[str] = Query(None),
    date_to: Optional[str] = Query(None),
    top_n: int = Query(10, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """
    Generate vendor analysis report
    """
    return {
        "report_name": "Vendor Analysis Report",
        "generated_at": datetime.utcnow().isoformat(),
        "parameters": {
            "date_from": date_from,
            "date_to": date_to,
            "top_n": top_n
        },
        "top_vendors": [
            {
                "vendor_id": "V001",
                "vendor_name": "Acme Corp",
                "invoice_count": 156,
                "total_amount": 456789.00,
                "avg_processing_time": 2.3,
                "on_time_payment_rate": 95.5
            },
            {
                "vendor_id": "V002",
                "vendor_name": "Tech Solutions",
                "invoice_count": 134,
                "total_amount": 398234.00,
                "avg_processing_time": 1.8,
                "on_time_payment_rate": 98.2
            }
        ]
    }


@router.get("/export/{report_id}")
async def export_report(
    report_id: str,
    format: str = Query("csv", enum=["csv", "json"]),
    date_from: Optional[str] = Query(None),
    date_to: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """
    Export report in specified format
    """
    # Generate sample data
    data = [
        {"invoice_number": "INV-001", "vendor": "Acme Corp", "amount": 1250.00, "status": "approved"},
        {"invoice_number": "INV-002", "vendor": "Tech Solutions", "amount": 875.00, "status": "pending"},
        {"invoice_number": "INV-003", "vendor": "Global Supplies", "amount": 2100.00, "status": "approved"},
    ]
    
    if format == "csv":
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
        output.seek(0)
        
        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename={report_id}_{datetime.utcnow().strftime('%Y%m%d')}.csv"
            }
        )
    else:
        return {
            "report_id": report_id,
            "generated_at": datetime.utcnow().isoformat(),
            "data": data
        }


@router.post("/schedule")
async def schedule_report(
    report_id: str,
    schedule: str = Query(..., description="Cron expression"),
    recipients: list[str] = Query(...),
    format: str = Query("pdf"),
    current_user: dict = Depends(get_current_user)
):
    """
    Schedule automated report generation
    """
    return {
        "message": "Report scheduled successfully",
        "report_id": report_id,
        "schedule": schedule,
        "recipients": recipients,
        "format": format,
        "next_run": (datetime.utcnow() + timedelta(days=1)).isoformat()
    }
