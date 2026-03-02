"""
Invoice models - Extended with SAP invoice posting fields
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, datetime
from enum import Enum


class InvoiceStatus(str, Enum):
    """Invoice status enum"""
    DRAFT = "draft"
    PENDING = "pending"
    IN_REVIEW = "in_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    PAID = "paid"
    CANCELLED = "cancelled"


class InvoiceLineItem(BaseModel):
    """Invoice line item model - SAP compatible"""
    id: Optional[str] = None
    item_number: Optional[int] = None  # SAP item number
    description: str
    quantity: float = 1
    unit_price: float
    amount: float
    gl_account: Optional[str] = None  # G/L Account
    cost_center: Optional[str] = None  # Cost Center
    profit_center: Optional[str] = None  # Profit Center
    wbs_element: Optional[str] = None  # WBS Element
    internal_order: Optional[str] = None  # Internal Order
    tax_code: Optional[str] = None  # Tax Code
    tax_amount: Optional[float] = None
    withholding_tax_code: Optional[str] = None  # Withholding Tax Code
    assignment: Optional[str] = None  # Assignment field
    text: Optional[str] = None  # Item text


class InvoiceBase(BaseModel):
    """Base invoice model with SAP invoice posting fields"""
    # Vendor Information
    vendor_id: str  # SAP Vendor Number
    vendor_name: str
    
    # Document Information
    invoice_date: str  # Invoice Date (Posting Date)
    document_date: Optional[str] = None  # Document Date
    baseline_date: Optional[str] = None  # Baseline Date for Payment Terms
    due_date: str  # Due Date
    
    # SAP Organizational Data
    company_code: Optional[str] = None  # SAP Company Code (e.g., 1000)
    business_area: Optional[str] = None  # Business Area
    fiscal_year: Optional[str] = None  # Fiscal Year
    fiscal_period: Optional[str] = None  # Posting Period
    
    # Amount Information
    amount: float  # Net Amount
    tax_amount: float = 0  # Tax Amount
    total_amount: float  # Gross Amount
    currency: str = "USD"  # Currency Key
    local_currency: Optional[str] = None  # Local Currency
    exchange_rate: Optional[float] = None  # Exchange Rate
    
    # Payment Information
    payment_terms: Optional[str] = None  # Payment Terms Key (e.g., Z030)
    payment_method: Optional[str] = None  # Payment Method (e.g., T for Transfer)
    payment_block: Optional[str] = None  # Payment Block Key
    house_bank: Optional[str] = None  # House Bank
    partner_bank_type: Optional[str] = None  # Partner Bank Type
    
    # Reference Information
    po_number: Optional[str] = None  # Purchase Order Number
    reference: Optional[str] = None  # Reference Field
    document_header_text: Optional[str] = None  # Document Header Text
    invoice_reference: Optional[str] = None  # External Invoice Reference
    
    # Tax Information
    tax_code: Optional[str] = None  # Tax Code (e.g., V1)
    calculate_tax: bool = True  # Calculate Tax Automatically
    withholding_tax_code: Optional[str] = None  # Withholding Tax Code
    
    # Additional SAP Fields
    special_gl: Optional[str] = None  # Special G/L Indicator
    trading_partner: Optional[str] = None  # Trading Partner
    
    description: Optional[str] = None
    source_system: Optional[str] = "Manual"
    
    # File attachment
    attachment_filename: Optional[str] = None
    attachment_path: Optional[str] = None


class InvoiceCreate(InvoiceBase):
    """Invoice creation model"""
    line_items: Optional[List[InvoiceLineItem]] = None
    is_draft: bool = False  # Whether to save as draft


class InvoiceDraft(BaseModel):
    """Invoice draft model - allows partial data"""
    # Vendor Information (optional for drafts)
    vendor_id: Optional[str] = None
    vendor_name: Optional[str] = None
    
    # Document Information
    invoice_date: Optional[str] = None
    document_date: Optional[str] = None
    baseline_date: Optional[str] = None
    due_date: Optional[str] = None
    
    # SAP Organizational Data
    company_code: Optional[str] = None
    business_area: Optional[str] = None
    fiscal_year: Optional[str] = None
    fiscal_period: Optional[str] = None
    
    # Amount Information
    amount: Optional[float] = None
    tax_amount: Optional[float] = None
    total_amount: Optional[float] = None
    currency: str = "USD"
    local_currency: Optional[str] = None
    exchange_rate: Optional[float] = None
    
    # Payment Information
    payment_terms: Optional[str] = None
    payment_method: Optional[str] = None
    payment_block: Optional[str] = None
    house_bank: Optional[str] = None
    partner_bank_type: Optional[str] = None
    
    # Reference Information
    po_number: Optional[str] = None
    reference: Optional[str] = None
    document_header_text: Optional[str] = None
    invoice_reference: Optional[str] = None
    
    # Tax Information
    tax_code: Optional[str] = None
    calculate_tax: bool = True
    withholding_tax_code: Optional[str] = None
    
    # Additional SAP Fields
    special_gl: Optional[str] = None
    trading_partner: Optional[str] = None
    
    description: Optional[str] = None
    source_system: Optional[str] = "Manual"
    
    # File attachment
    attachment_filename: Optional[str] = None
    attachment_path: Optional[str] = None
    
    # Line items
    line_items: Optional[List[InvoiceLineItem]] = None


class InvoiceUpdate(BaseModel):
    """Invoice update model with all SAP fields"""
    vendor_id: Optional[str] = None
    vendor_name: Optional[str] = None
    invoice_date: Optional[str] = None
    document_date: Optional[str] = None
    baseline_date: Optional[str] = None
    due_date: Optional[str] = None
    company_code: Optional[str] = None
    business_area: Optional[str] = None
    fiscal_year: Optional[str] = None
    fiscal_period: Optional[str] = None
    amount: Optional[float] = None
    tax_amount: Optional[float] = None
    total_amount: Optional[float] = None
    currency: Optional[str] = None
    local_currency: Optional[str] = None
    exchange_rate: Optional[float] = None
    payment_terms: Optional[str] = None
    payment_method: Optional[str] = None
    payment_block: Optional[str] = None
    house_bank: Optional[str] = None
    partner_bank_type: Optional[str] = None
    po_number: Optional[str] = None
    reference: Optional[str] = None
    document_header_text: Optional[str] = None
    invoice_reference: Optional[str] = None
    tax_code: Optional[str] = None
    calculate_tax: Optional[bool] = None
    withholding_tax_code: Optional[str] = None
    special_gl: Optional[str] = None
    trading_partner: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    attachment_filename: Optional[str] = None
    attachment_path: Optional[str] = None
    line_items: Optional[List[InvoiceLineItem]] = None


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
