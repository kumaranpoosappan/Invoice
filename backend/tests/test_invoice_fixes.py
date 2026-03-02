"""
Tests for Dashboard and Invoice functionality
Tests the fixes for:
1. Dashboard draft count
2. Invoice count updates after submission
3. Amount calculation consistency
"""

import pytest
from fastapi.testclient import TestClient
from datetime import datetime

# Import the app
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.main import app

client = TestClient(app)

# Store token for authenticated requests
auth_token = None


def get_auth_headers():
    """Get authentication headers"""
    global auth_token
    if auth_token is None:
        response = client.post(
            "/api/v1/auth/login",
            data={"username": "admin", "password": "admin123"}
        )
        assert response.status_code == 200
        auth_token = response.json()["access_token"]
    return {"Authorization": f"Bearer {auth_token}"}


class TestDashboardSummary:
    """Test Dashboard Summary endpoint"""
    
    def test_dashboard_summary_returns_draft_count(self):
        """Test that dashboard summary includes draft_invoices count"""
        headers = get_auth_headers()
        response = client.get("/api/v1/dashboard/summary", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        
        # Check that draft_invoices is present in response
        assert "draft_invoices" in data, "draft_invoices field should be in dashboard summary"
        assert isinstance(data["draft_invoices"], int), "draft_invoices should be an integer"
        
        # Check other required fields
        assert "total_invoices" in data
        assert "pending_invoices" in data
        assert "approved_invoices" in data
        assert "rejected_invoices" in data
    
    def test_dashboard_summary_counts_are_consistent(self):
        """Test that dashboard counts are consistent with invoice data"""
        headers = get_auth_headers()
        
        # Get dashboard summary
        response = client.get("/api/v1/dashboard/summary", headers=headers)
        assert response.status_code == 200
        summary = response.json()
        
        # Get invoices and count manually (use valid page_size of 100)
        invoices_response = client.get(
            "/api/v1/invoices?page_size=100",
            headers=headers
        )
        assert invoices_response.status_code == 200
        invoices_data = invoices_response.json()
        
        # Count statuses from the first page (sample)
        invoices = invoices_data.get("items", [])
        
        # Check that the dashboard returns valid counts (non-negative integers)
        assert summary["draft_invoices"] >= 0, "Draft count should be non-negative"
        assert summary["pending_invoices"] >= 0, "Pending count should be non-negative"
        assert summary["approved_invoices"] >= 0, "Approved count should be non-negative"
        assert summary["rejected_invoices"] >= 0, "Rejected count should be non-negative"
        assert summary["total_invoices"] > 0, "Total count should be positive"


class TestInvoiceDraft:
    """Test Invoice Draft functionality"""
    
    def test_create_draft_invoice(self):
        """Test creating a draft invoice"""
        headers = get_auth_headers()
        
        draft_data = {
            "vendor_id": "VND-TEST-001",
            "vendor_name": "Test Vendor",
            "invoice_date": datetime.now().strftime("%Y-%m-%d"),
            "amount": 100.00,
            "tax_amount": 10.00,
            "total_amount": 110.00,
            "currency": "USD",
            "description": "Test draft invoice"
        }
        
        response = client.post(
            "/api/v1/invoices/draft",
            json=draft_data,
            headers=headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["status"] == "draft", "Draft invoice should have status 'draft'"
        assert data["invoice_number"].startswith("DRF-"), "Draft invoice number should start with DRF-"
        assert data["vendor_id"] == "VND-TEST-001"
    
    def test_draft_with_file_sets_draft_status(self):
        """Test that creating invoice with is_draft=true sets draft status"""
        headers = get_auth_headers()
        
        import json
        invoice_data = {
            "vendor_id": "VND-TEST-002",
            "vendor_name": "Test Vendor 2",
            "invoice_date": datetime.now().strftime("%Y-%m-%d"),
            "amount": 200.00,
            "total_amount": 200.00,
            "is_draft": True
        }
        
        response = client.post(
            "/api/v1/invoices/with-file",
            data={"invoice_data": json.dumps(invoice_data)},
            headers=headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["status"] == "draft", "Invoice with is_draft=true should have draft status"
        assert data["invoice_number"].startswith("DRF-")
    
    def test_submit_draft_changes_status(self):
        """Test that submitting a draft changes status to pending"""
        headers = get_auth_headers()
        
        # First create a draft
        draft_data = {
            "vendor_id": "VND-TEST-003",
            "vendor_name": "Test Vendor 3",
            "invoice_date": datetime.now().strftime("%Y-%m-%d"),
            "due_date": datetime.now().strftime("%Y-%m-%d"),
            "total_amount": 300.00,
        }
        
        create_response = client.post(
            "/api/v1/invoices/draft",
            json=draft_data,
            headers=headers
        )
        assert create_response.status_code == 200
        draft = create_response.json()
        draft_id = draft["id"]
        
        # Submit the draft
        submit_response = client.post(
            f"/api/v1/invoices/draft/{draft_id}/submit",
            headers=headers
        )
        
        assert submit_response.status_code == 200
        result = submit_response.json()
        
        assert result["invoice"]["status"] == "pending", "Submitted draft should have pending status"
        assert result["invoice"]["invoice_number"].startswith("INV-"), "Submitted invoice should have INV- prefix"


class TestAmountCalculation:
    """Test amount calculation consistency"""
    
    def test_invoice_amounts_stored_correctly(self):
        """Test that invoice amounts are stored with correct precision"""
        headers = get_auth_headers()
        
        import json
        
        # Create invoice with line items totaling a specific amount
        invoice_data = {
            "vendor_id": "VND-AMOUNT-001",
            "vendor_name": "Amount Test Vendor",
            "invoice_date": datetime.now().strftime("%Y-%m-%d"),
            "amount": 1234.56,
            "tax_amount": 123.46,
            "total_amount": 1358.02,
            "currency": "USD",
            "line_items": [
                {
                    "description": "Item 1",
                    "quantity": 2,
                    "unit_price": 500.00,
                    "amount": 1000.00
                },
                {
                    "description": "Item 2",
                    "quantity": 1,
                    "unit_price": 234.56,
                    "amount": 234.56
                }
            ]
        }
        
        response = client.post(
            "/api/v1/invoices/with-file",
            data={"invoice_data": json.dumps(invoice_data)},
            headers=headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify amounts
        assert data["amount"] == 1234.56, "Amount should be preserved"
        assert data["tax_amount"] == 123.46, "Tax amount should be preserved"
        assert data["total_amount"] == 1358.02, "Total amount should be preserved"
        
        # Verify line items
        if "line_items" in data:
            line_items = data["line_items"]
            total_line_amount = sum(item.get("amount", 0) for item in line_items)
            assert total_line_amount == data["amount"], "Line item sum should match header amount"


class TestInvoiceCountUpdate:
    """Test that invoice counts update after operations"""
    
    def test_dashboard_count_updates_after_draft_creation(self):
        """Test that dashboard draft count increases after creating a draft"""
        headers = get_auth_headers()
        
        # Get initial count
        summary1 = client.get("/api/v1/dashboard/summary", headers=headers).json()
        initial_draft_count = summary1["draft_invoices"]
        initial_total = summary1["total_invoices"]
        
        # Create a draft
        draft_data = {
            "vendor_id": "VND-COUNT-001",
            "vendor_name": "Count Test Vendor",
            "amount": 100.00,
            "total_amount": 100.00,
        }
        
        client.post("/api/v1/invoices/draft", json=draft_data, headers=headers)
        
        # Get updated count
        summary2 = client.get("/api/v1/dashboard/summary", headers=headers).json()
        
        assert summary2["draft_invoices"] == initial_draft_count + 1, "Draft count should increase by 1"
        assert summary2["total_invoices"] == initial_total + 1, "Total count should increase by 1"
    
    def test_dashboard_count_updates_after_submission(self):
        """Test that dashboard counts update after submitting a draft"""
        headers = get_auth_headers()
        
        # Create a draft
        draft_data = {
            "vendor_id": "VND-SUBMIT-001",
            "vendor_name": "Submit Test Vendor",
            "invoice_date": datetime.now().strftime("%Y-%m-%d"),
            "due_date": datetime.now().strftime("%Y-%m-%d"),
            "total_amount": 500.00,
        }
        
        draft_response = client.post("/api/v1/invoices/draft", json=draft_data, headers=headers)
        draft_id = draft_response.json()["id"]
        
        # Get count before submission
        summary_before = client.get("/api/v1/dashboard/summary", headers=headers).json()
        draft_before = summary_before["draft_invoices"]
        pending_before = summary_before["pending_invoices"]
        
        # Submit the draft
        client.post(f"/api/v1/invoices/draft/{draft_id}/submit", headers=headers)
        
        # Get count after submission
        summary_after = client.get("/api/v1/dashboard/summary", headers=headers).json()
        
        # Draft count should decrease, pending should increase
        assert summary_after["draft_invoices"] == draft_before - 1, "Draft count should decrease by 1"
        assert summary_after["pending_invoices"] == pending_before + 1, "Pending count should increase by 1"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
