"""
Invoice models
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, datetime
from enum import Enum


class InvoiceStatus(str, Enum):
    """Invoice status enum"""
    PENDING = "pending"
    IN_REVIEW = "in_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    PAID = "paid"
    CANCELLED = "cancelled"


class InvoiceLineItem(BaseModel):
    """Invoice line item model"""
    id: Optional[str] = None
    description: str
    quantity: float = 1
    unit_price: float
    amount: float
    gl_account: Optional[str] = None
    cost_center: Optional[str] = None
    tax_code: Optional[str] = None


class InvoiceBase(BaseModel):
    """Base invoice model"""
    vendor_id: str
    vendor_name: str
    invoice_date: str
    due_date: str
    amount: float
    tax_amount: float = 0
    total_amount: float
    currency: str = "USD"
    payment_terms: Optional[str] = None
    po_number: Optional[str] = None
    description: Optional[str] = None
    source_system: Optional[str] = "Manual"


class InvoiceCreate(InvoiceBase):
    """Invoice creation model"""
    line_items: Optional[List[InvoiceLineItem]] = None


class InvoiceUpdate(BaseModel):
    """Invoice update model"""
    vendor_id: Optional[str] = None
    vendor_name: Optional[str] = None
    invoice_date: Optional[str] = None
    due_date: Optional[str] = None
    amount: Optional[float] = None
    tax_amount: Optional[float] = None
    total_amount: Optional[float] = None
    currency: Optional[str] = None
    payment_terms: Optional[str] = None
    po_number: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None


class Invoice(InvoiceBase):
    """Full invoice model"""
    id: str
    invoice_number: str
    status: str = "pending"
    created_at: str
    updated_at: str
    created_by: Optional[str] = None
    line_items: Optional[List[InvoiceLineItem]] = None
    
    class Config:
        from_attributes = True


class InvoiceListResponse(BaseModel):
    """Paginated invoice list response"""
    items: List[dict]
    total: int
    page: int
    page_size: int
    total_pages: int


class InvoiceApproval(BaseModel):
    """Invoice approval action model"""
    action: str  # approve, reject, request_info
    comments: Optional[str] = None
    reason: Optional[str] = None
