"""
Invoice routes - CRUD operations
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Path
from typing import Optional, List
from datetime import datetime, timedelta
import random
import uuid

from app.core.security import get_current_user
from app.models.invoice import (
    Invoice, InvoiceCreate, InvoiceUpdate, 
    InvoiceListResponse, InvoiceStatus, InvoiceLineItem
)

router = APIRouter(prefix="/invoices")

# Mock invoice database
def generate_mock_invoices(count: int = 100) -> List[dict]:
    """Generate mock invoice data"""
    vendors = [
        "Acme Corp", "Global Supplies", "Tech Solutions", "Office Pro",
        "Industrial Co", "Service Plus", "Prime Vendors", "Quality Parts"
    ]
    statuses = ["pending", "approved", "in_review", "rejected", "paid"]
    
    invoices = []
    for i in range(count):
        invoice_date = datetime.utcnow() - timedelta(days=random.randint(0, 90))
        due_date = invoice_date + timedelta(days=random.randint(15, 45))
        
        invoices.append({
            "id": str(uuid.uuid4()),
            "invoice_number": f"INV-2026-{str(i+1).zfill(6)}",
            "vendor_id": f"VND-{random.randint(1000, 9999)}",
            "vendor_name": random.choice(vendors),
            "invoice_date": invoice_date.date().isoformat(),
            "due_date": due_date.date().isoformat(),
            "amount": round(random.uniform(500, 50000), 2),
            "tax_amount": round(random.uniform(50, 5000), 2),
            "total_amount": round(random.uniform(550, 55000), 2),
            "currency": "USD",
            "status": random.choice(statuses),
            "payment_terms": random.choice(["Net 15", "Net 30", "Net 45", "Net 60"]),
            "po_number": f"PO-{random.randint(10000, 99999)}",
            "description": f"Invoice for goods and services - Order #{random.randint(1000, 9999)}",
            "created_at": invoice_date.isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "created_by": "system",
            "source_system": random.choice(["SAP", "Oracle", "Manual", "EDI"])
        })
    
    return invoices

MOCK_INVOICES = generate_mock_invoices(100)


@router.get("", response_model=InvoiceListResponse)
async def get_invoices(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None),
    vendor: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc", enum=["asc", "desc"]),
    date_from: Optional[str] = Query(None),
    date_to: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """
    Get paginated list of invoices with filtering and sorting
    """
    filtered = MOCK_INVOICES.copy()
    
    # Apply filters
    if status:
        filtered = [inv for inv in filtered if inv["status"] == status]
    
    if vendor:
        filtered = [inv for inv in filtered if vendor.lower() in inv["vendor_name"].lower()]
    
    if search:
        filtered = [
            inv for inv in filtered 
            if search.lower() in inv["invoice_number"].lower() 
            or search.lower() in inv["vendor_name"].lower()
            or search.lower() in inv.get("po_number", "").lower()
        ]
    
    # Sort
    reverse = sort_order == "desc"
    filtered.sort(key=lambda x: x.get(sort_by, ""), reverse=reverse)
    
    # Paginate
    total = len(filtered)
    start = (page - 1) * page_size
    end = start + page_size
    paginated = filtered[start:end]
    
    return {
        "items": paginated,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size
    }


@router.get("/{invoice_id}")
async def get_invoice(
    invoice_id: str = Path(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Get single invoice by ID
    """
    invoice = next((inv for inv in MOCK_INVOICES if inv["id"] == invoice_id), None)
    
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    
    # Add line items
    invoice["line_items"] = [
        {
            "id": str(uuid.uuid4()),
            "description": "Product/Service Item 1",
            "quantity": random.randint(1, 10),
            "unit_price": round(random.uniform(100, 1000), 2),
            "amount": round(random.uniform(100, 10000), 2),
            "gl_account": f"6{random.randint(10000, 99999)}",
            "cost_center": f"CC{random.randint(100, 999)}"
        }
        for _ in range(random.randint(1, 5))
    ]
    
    # Add attachments info
    invoice["attachments"] = [
        {
            "id": str(uuid.uuid4()),
            "filename": "invoice_scan.pdf",
            "file_type": "application/pdf",
            "file_size": 245678,
            "uploaded_at": datetime.utcnow().isoformat()
        }
    ]
    
    # Add approval history
    invoice["approval_history"] = [
        {
            "id": str(uuid.uuid4()),
            "action": "submitted",
            "user": "John Doe",
            "timestamp": (datetime.utcnow() - timedelta(days=5)).isoformat(),
            "comments": "Initial submission"
        },
        {
            "id": str(uuid.uuid4()),
            "action": "reviewed",
            "user": "Jane Smith",
            "timestamp": (datetime.utcnow() - timedelta(days=3)).isoformat(),
            "comments": "Reviewed and verified"
        }
    ]
    
    return invoice


@router.post("")
async def create_invoice(
    invoice: InvoiceCreate,
    current_user: dict = Depends(get_current_user)
):
    """
    Create a new invoice
    """
    new_invoice = {
        "id": str(uuid.uuid4()),
        "invoice_number": f"INV-2026-{str(len(MOCK_INVOICES) + 1).zfill(6)}",
        **invoice.model_dump(),
        "status": "pending",
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat(),
        "created_by": current_user["username"]
    }
    
    MOCK_INVOICES.insert(0, new_invoice)
    
    return new_invoice


@router.put("/{invoice_id}")
async def update_invoice(
    invoice_id: str,
    invoice_update: InvoiceUpdate,
    current_user: dict = Depends(get_current_user)
):
    """
    Update an existing invoice
    """
    invoice_idx = next(
        (idx for idx, inv in enumerate(MOCK_INVOICES) if inv["id"] == invoice_id),
        None
    )
    
    if invoice_idx is None:
        raise HTTPException(status_code=404, detail="Invoice not found")
    
    update_data = invoice_update.model_dump(exclude_unset=True)
    update_data["updated_at"] = datetime.utcnow().isoformat()
    
    MOCK_INVOICES[invoice_idx].update(update_data)
    
    return MOCK_INVOICES[invoice_idx]


@router.delete("/{invoice_id}")
async def delete_invoice(
    invoice_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Delete an invoice
    """
    global MOCK_INVOICES
    
    invoice = next((inv for inv in MOCK_INVOICES if inv["id"] == invoice_id), None)
    
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    
    MOCK_INVOICES = [inv for inv in MOCK_INVOICES if inv["id"] != invoice_id]
    
    return {"message": "Invoice deleted successfully"}


@router.post("/{invoice_id}/approve")
async def approve_invoice(
    invoice_id: str,
    comments: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """
    Approve an invoice
    """
    invoice_idx = next(
        (idx for idx, inv in enumerate(MOCK_INVOICES) if inv["id"] == invoice_id),
        None
    )
    
    if invoice_idx is None:
        raise HTTPException(status_code=404, detail="Invoice not found")
    
    MOCK_INVOICES[invoice_idx]["status"] = "approved"
    MOCK_INVOICES[invoice_idx]["updated_at"] = datetime.utcnow().isoformat()
    
    return {
        "message": "Invoice approved successfully",
        "invoice": MOCK_INVOICES[invoice_idx]
    }


@router.post("/{invoice_id}/reject")
async def reject_invoice(
    invoice_id: str,
    reason: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Reject an invoice
    """
    invoice_idx = next(
        (idx for idx, inv in enumerate(MOCK_INVOICES) if inv["id"] == invoice_id),
        None
    )
    
    if invoice_idx is None:
        raise HTTPException(status_code=404, detail="Invoice not found")
    
    MOCK_INVOICES[invoice_idx]["status"] = "rejected"
    MOCK_INVOICES[invoice_idx]["rejection_reason"] = reason
    MOCK_INVOICES[invoice_idx]["updated_at"] = datetime.utcnow().isoformat()
    
    return {
        "message": "Invoice rejected",
        "invoice": MOCK_INVOICES[invoice_idx]
    }


@router.get("/{invoice_id}/audit-trail")
async def get_invoice_audit_trail(
    invoice_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get audit trail for an invoice
    """
    invoice = next((inv for inv in MOCK_INVOICES if inv["id"] == invoice_id), None)
    
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    
    return {
        "invoice_id": invoice_id,
        "audit_trail": [
            {
                "timestamp": (datetime.utcnow() - timedelta(days=5)).isoformat(),
                "action": "CREATED",
                "user": "John Doe",
                "details": "Invoice created"
            },
            {
                "timestamp": (datetime.utcnow() - timedelta(days=4)).isoformat(),
                "action": "UPDATED",
                "user": "John Doe",
                "details": "Line items updated"
            },
            {
                "timestamp": (datetime.utcnow() - timedelta(days=3)).isoformat(),
                "action": "SUBMITTED",
                "user": "John Doe",
                "details": "Submitted for approval"
            },
            {
                "timestamp": (datetime.utcnow() - timedelta(days=1)).isoformat(),
                "action": "REVIEWED",
                "user": "Jane Smith",
                "details": "Invoice reviewed"
            }
        ]
    }
