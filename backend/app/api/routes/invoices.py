"""
Invoice routes - CRUD operations with file upload support
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Path, UploadFile, File, Form
from fastapi.responses import FileResponse
from typing import Optional, List
from datetime import datetime, timedelta
import random
import uuid
import os
import json
import shutil

from app.core.security import get_current_user
from app.models.invoice import (
    Invoice, InvoiceCreate, InvoiceUpdate, InvoiceDraft,
    InvoiceListResponse, InvoiceStatus, InvoiceLineItem
)

router = APIRouter(prefix="/invoices")

# Configure upload directory and data directory
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "data")
UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "uploads")
INVOICES_FILE = os.path.join(DATA_DIR, "invoices.json")
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)


def save_invoices_to_file(invoices: List[dict]):
    """Save invoices to JSON file for persistence"""
    try:
        with open(INVOICES_FILE, 'w') as f:
            json.dump(invoices, f, indent=2, default=str)
    except Exception as e:
        print(f"Error saving invoices: {e}")


def load_invoices_from_file() -> List[dict]:
    """Load invoices from JSON file"""
    try:
        if os.path.exists(INVOICES_FILE):
            with open(INVOICES_FILE, 'r') as f:
                return json.load(f)
    except Exception as e:
        print(f"Error loading invoices: {e}")
    return None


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
        amount = round(random.uniform(500, 50000), 2)
        tax_amount = round(amount * 0.1, 2)
        total_amount = round(amount + tax_amount, 2)
        
        invoices.append({
            "id": str(uuid.uuid4()),
            "invoice_number": f"INV-2026-{str(i+1).zfill(6)}",
            "vendor_id": f"VND-{random.randint(1000, 9999)}",
            "vendor_name": random.choice(vendors),
            "invoice_date": invoice_date.date().isoformat(),
            "due_date": due_date.date().isoformat(),
            "amount": amount,
            "tax_amount": tax_amount,
            "total_amount": total_amount,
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


# Load existing invoices or generate new ones
_loaded_invoices = load_invoices_from_file()
if _loaded_invoices is not None:
    MOCK_INVOICES = _loaded_invoices
    print(f"Loaded {len(MOCK_INVOICES)} invoices from file")
else:
    MOCK_INVOICES = generate_mock_invoices(100)
    save_invoices_to_file(MOCK_INVOICES)
    print(f"Generated {len(MOCK_INVOICES)} new invoices")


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
    
    # Check if invoice already has line items (e.g., from a draft/created invoice)
    if "line_items" not in invoice or not invoice["line_items"]:
        # Generate line items that add up to the invoice amount
        total_amount = invoice.get("total_amount", 0)
        tax_amount = invoice.get("tax_amount", 0)
        subtotal = round(total_amount - tax_amount, 2)
        
        # Generate 3-5 line items that sum to subtotal
        num_items = random.randint(3, 5)
        line_items = []
        remaining = subtotal
        
        for i in range(num_items):
            if i == num_items - 1:
                # Last item gets the remaining amount
                item_amount = remaining
            else:
                # Random portion of remaining (10-40%)
                item_amount = round(remaining * random.uniform(0.1, 0.4), 2)
                remaining = round(remaining - item_amount, 2)
            
            # Generate quantity and calculate unit price
            quantity = random.randint(1, 10)
            unit_price = round(item_amount / quantity, 2)
            # Recalculate amount to ensure it matches qty * unit_price
            item_amount = round(quantity * unit_price, 2)
            
            line_items.append({
                "id": str(uuid.uuid4()),
                "description": f"Product/Service Item {i + 1}",
                "quantity": quantity,
                "unit_price": unit_price,
                "amount": item_amount,
                "gl_account": f"6{random.randint(10000, 99999)}",
                "cost_center": f"CC{random.randint(100, 999)}"
            })
        
        # Recalculate subtotal from line items to ensure consistency
        calculated_subtotal = sum(item["amount"] for item in line_items)
        invoice["line_items"] = line_items
        invoice["amount"] = calculated_subtotal
        invoice["tax_amount"] = round(calculated_subtotal * 0.1, 2)
        invoice["total_amount"] = round(calculated_subtotal + invoice["tax_amount"], 2)
    
    # Only add mock attachments if no real attachments exist
    if "attachments" not in invoice or not invoice["attachments"]:
        # Check if there's a stored file
        if "attachment_path" in invoice and invoice["attachment_path"]:
            file_path = os.path.join(UPLOAD_DIR, invoice["attachment_path"])
            file_size = os.path.getsize(file_path) if os.path.exists(file_path) else 0
            invoice["attachments"] = [{
                "id": str(uuid.uuid4()),
                "filename": invoice.get("attachment_filename", "invoice.pdf"),
                "file_type": "application/pdf",
                "file_size": file_size,
                "uploaded_at": invoice.get("created_at", datetime.utcnow().isoformat())
            }]
        # Don't add mock attachments for invoices without files
    
    # Only add mock approval history if none exists
    if "approval_history" not in invoice or not invoice["approval_history"]:
        invoice["approval_history"] = [
            {
                "id": str(uuid.uuid4()),
                "action": "submitted",
                "user": invoice.get("created_by", "System"),
                "timestamp": invoice.get("created_at", datetime.utcnow().isoformat()),
                "comments": "Initial submission"
            }
        ]
        
        # Add review history if the invoice was reviewed
        if invoice.get("status") in ["approved", "rejected", "paid"]:
            invoice["approval_history"].append({
                "id": str(uuid.uuid4()),
                "action": "reviewed",
                "user": invoice.get("submitted_by", "Reviewer"),
                "timestamp": invoice.get("updated_at", datetime.utcnow().isoformat()),
                "comments": "Reviewed and verified"
            })
    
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
    save_invoices_to_file(MOCK_INVOICES)  # Persist changes
    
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
    save_invoices_to_file(MOCK_INVOICES)  # Persist changes
    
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
    save_invoices_to_file(MOCK_INVOICES)  # Persist changes
    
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
    save_invoices_to_file(MOCK_INVOICES)  # Persist changes
    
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
    save_invoices_to_file(MOCK_INVOICES)  # Persist changes
    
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


# ============== File Upload Endpoints ==============

@router.post("/upload")
async def upload_invoice_file(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Upload an invoice PDF file
    Returns the file ID and path for later association with an invoice
    """
    # Validate file type
    allowed_types = ["application/pdf", "image/png", "image/jpeg", "image/jpg"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"File type not allowed. Allowed types: {', '.join(allowed_types)}"
        )
    
    # Generate unique filename
    file_id = str(uuid.uuid4())
    file_extension = os.path.splitext(file.filename)[1] if file.filename else ".pdf"
    stored_filename = f"{file_id}{file_extension}"
    file_path = os.path.join(UPLOAD_DIR, stored_filename)
    
    # Save file
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")
    
    return {
        "file_id": file_id,
        "filename": file.filename,
        "stored_filename": stored_filename,
        "file_path": file_path,
        "content_type": file.content_type,
        "size": os.path.getsize(file_path),
        "uploaded_at": datetime.utcnow().isoformat(),
        "uploaded_by": current_user["username"]
    }


@router.get("/files/{file_id}")
async def get_invoice_file(
    file_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get/download an uploaded invoice file by file_id
    """
    # Find file with matching ID
    for filename in os.listdir(UPLOAD_DIR):
        if filename.startswith(file_id):
            file_path = os.path.join(UPLOAD_DIR, filename)
            
            # Try to find the original filename from invoice data
            original_filename = filename
            for inv in MOCK_INVOICES:
                if inv.get("attachment_path") == filename:
                    original_filename = inv.get("attachment_filename", filename)
                    break
            
            content_type = "application/pdf" if filename.endswith(".pdf") else "application/octet-stream"
            return FileResponse(
                path=file_path,
                filename=original_filename,
                media_type=content_type
            )
    
    raise HTTPException(status_code=404, detail="File not found")


@router.get("/{invoice_id}/attachment")
async def get_invoice_attachment(
    invoice_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get/download the attachment for a specific invoice
    """
    invoice = next((inv for inv in MOCK_INVOICES if inv["id"] == invoice_id), None)
    
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    
    attachment_path = invoice.get("attachment_path")
    if not attachment_path:
        raise HTTPException(status_code=404, detail="No attachment found for this invoice")
    
    file_path = os.path.join(UPLOAD_DIR, attachment_path)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Attachment file not found")
    
    original_filename = invoice.get("attachment_filename", attachment_path)
    content_type = "application/pdf" if attachment_path.endswith(".pdf") else "application/octet-stream"
    
    return FileResponse(
        path=file_path,
        filename=original_filename,
        media_type=content_type
    )


@router.delete("/files/{file_id}")
async def delete_invoice_file(
    file_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Delete an uploaded invoice file
    """
    # Find and delete file with matching ID
    for filename in os.listdir(UPLOAD_DIR):
        if filename.startswith(file_id):
            file_path = os.path.join(UPLOAD_DIR, filename)
            os.remove(file_path)
            return {"message": "File deleted successfully"}
    
    raise HTTPException(status_code=404, detail="File not found")


# ============== Draft Endpoints ==============

@router.post("/draft")
async def save_invoice_draft(
    draft: InvoiceDraft,
    current_user: dict = Depends(get_current_user)
):
    """
    Save an invoice as a draft (allows partial data)
    """
    draft_id = str(uuid.uuid4())
    invoice_number = f"DRF-{datetime.utcnow().strftime('%Y')}-{str(len(MOCK_INVOICES) + 1).zfill(6)}"
    
    draft_data = draft.model_dump(exclude_unset=True)
    
    new_draft = {
        "id": draft_id,
        "invoice_number": invoice_number,
        "status": "draft",
        **draft_data,
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat(),
        "created_by": current_user["username"]
    }
    
    MOCK_INVOICES.insert(0, new_draft)
    save_invoices_to_file(MOCK_INVOICES)  # Persist changes
    
    return new_draft


@router.put("/draft/{invoice_id}")
async def update_invoice_draft(
    invoice_id: str,
    draft: InvoiceDraft,
    current_user: dict = Depends(get_current_user)
):
    """
    Update an existing draft invoice
    """
    invoice_idx = next(
        (idx for idx, inv in enumerate(MOCK_INVOICES) if inv["id"] == invoice_id),
        None
    )
    
    if invoice_idx is None:
        raise HTTPException(status_code=404, detail="Draft not found")
    
    if MOCK_INVOICES[invoice_idx].get("status") != "draft":
        raise HTTPException(status_code=400, detail="Only draft invoices can be updated via this endpoint")
    
    update_data = draft.model_dump(exclude_unset=True)
    update_data["updated_at"] = datetime.utcnow().isoformat()
    
    MOCK_INVOICES[invoice_idx].update(update_data)
    save_invoices_to_file(MOCK_INVOICES)  # Persist changes
    
    return MOCK_INVOICES[invoice_idx]


@router.post("/draft/{invoice_id}/submit")
async def submit_draft_invoice(
    invoice_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Submit a draft invoice (changes status from draft to pending)
    """
    invoice_idx = next(
        (idx for idx, inv in enumerate(MOCK_INVOICES) if inv["id"] == invoice_id),
        None
    )
    
    if invoice_idx is None:
        raise HTTPException(status_code=404, detail="Draft not found")
    
    invoice = MOCK_INVOICES[invoice_idx]
    
    if invoice.get("status") != "draft":
        raise HTTPException(status_code=400, detail="Only draft invoices can be submitted")
    
    # Validate required fields for submission
    required_fields = ["vendor_id", "vendor_name", "invoice_date", "due_date", "total_amount"]
    missing_fields = [f for f in required_fields if not invoice.get(f)]
    
    if missing_fields:
        raise HTTPException(
            status_code=400,
            detail=f"Missing required fields for submission: {', '.join(missing_fields)}"
        )
    
    # Update status and invoice number
    old_number = invoice.get("invoice_number", "")
    if old_number.startswith("DRF-"):
        invoice["invoice_number"] = old_number.replace("DRF-", "INV-")
    
    invoice["status"] = "pending"
    invoice["submitted_at"] = datetime.utcnow().isoformat()
    invoice["submitted_by"] = current_user["username"]
    invoice["updated_at"] = datetime.utcnow().isoformat()
    
    MOCK_INVOICES[invoice_idx] = invoice
    save_invoices_to_file(MOCK_INVOICES)  # Persist changes
    
    return {
        "message": "Invoice submitted successfully",
        "invoice": invoice
    }


# ============== Create Invoice with File ==============

@router.post("/with-file")
async def create_invoice_with_file(
    invoice_data: str = Form(...),
    file: Optional[UploadFile] = File(None),
    current_user: dict = Depends(get_current_user)
):
    """
    Create a new invoice with an optional file attachment
    invoice_data should be a JSON string of the invoice fields
    """
    try:
        invoice_dict = json.loads(invoice_data)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON in invoice_data")
    
    # Handle file upload if provided
    attachment_info = None
    if file:
        file_id = str(uuid.uuid4())
        file_extension = os.path.splitext(file.filename)[1] if file.filename else ".pdf"
        stored_filename = f"{file_id}{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, stored_filename)
        
        try:
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            
            attachment_info = {
                "file_id": file_id,
                "filename": file.filename,
                "stored_filename": stored_filename,
                "file_path": file_path,
                "content_type": file.content_type,
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")
    
    # Determine status
    is_draft = invoice_dict.pop("is_draft", False)
    status = "draft" if is_draft else "pending"
    prefix = "DRF" if is_draft else "INV"
    
    # Create invoice
    new_invoice = {
        "id": str(uuid.uuid4()),
        "invoice_number": f"{prefix}-{datetime.utcnow().strftime('%Y')}-{str(len(MOCK_INVOICES) + 1).zfill(6)}",
        "status": status,
        **invoice_dict,
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat(),
        "created_by": current_user["username"]
    }
    
    # Add attachment info if file was uploaded
    if attachment_info:
        new_invoice["attachment_filename"] = attachment_info["filename"]
        new_invoice["attachment_path"] = attachment_info["stored_filename"]
        new_invoice["attachments"] = [{
            "id": attachment_info["file_id"],
            "filename": attachment_info["filename"],
            "file_type": attachment_info["content_type"],
            "file_size": os.path.getsize(attachment_info["file_path"]),
            "uploaded_at": datetime.utcnow().isoformat()
        }]
    
    MOCK_INVOICES.insert(0, new_invoice)
    save_invoices_to_file(MOCK_INVOICES)  # Persist changes
    
    return new_invoice
