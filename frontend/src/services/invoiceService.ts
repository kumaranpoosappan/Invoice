import api from './api'
import { Invoice, PaginatedResponse } from '../types'

export interface InvoiceFilters {
  page?: number
  page_size?: number
  status?: string
  vendor?: string
  search?: string
  sort_by?: string
  sort_order?: 'asc' | 'desc'
  date_from?: string
  date_to?: string
}

export interface InvoiceLineItem {
  id?: string
  item_number?: number
  description: string
  quantity: number
  unit_price: number
  amount: number
  gl_account?: string
  cost_center?: string
  profit_center?: string
  wbs_element?: string
  internal_order?: string
  tax_code?: string
  tax_amount?: number
  withholding_tax_code?: string
  assignment?: string
  text?: string
}

export interface InvoiceDraft {
  // Vendor Information
  vendor_id?: string
  vendor_name?: string
  
  // Document Information
  invoice_date?: string
  document_date?: string
  baseline_date?: string
  due_date?: string
  
  // SAP Organizational Data
  company_code?: string
  business_area?: string
  fiscal_year?: string
  fiscal_period?: string
  
  // Amount Information
  amount?: number
  tax_amount?: number
  total_amount?: number
  currency?: string
  local_currency?: string
  exchange_rate?: number
  
  // Payment Information
  payment_terms?: string
  payment_method?: string
  payment_block?: string
  house_bank?: string
  partner_bank_type?: string
  
  // Reference Information
  po_number?: string
  reference?: string
  document_header_text?: string
  invoice_reference?: string
  
  // Tax Information
  tax_code?: string
  calculate_tax?: boolean
  withholding_tax_code?: string
  
  // Additional SAP Fields
  special_gl?: string
  trading_partner?: string
  
  description?: string
  source_system?: string
  
  // File attachment
  attachment_filename?: string
  attachment_path?: string
  
  // Line items
  line_items?: InvoiceLineItem[]
}

export interface FileUploadResponse {
  file_id: string
  filename: string
  stored_filename: string
  file_path: string
  content_type: string
  size: number
  uploaded_at: string
  uploaded_by: string
}

export const invoiceService = {
  async getInvoices(filters: InvoiceFilters = {}): Promise<PaginatedResponse<Invoice>> {
    const response = await api.get('/invoices', { params: filters })
    return response.data
  },
  
  async getInvoice(id: string): Promise<Invoice> {
    const response = await api.get(`/invoices/${id}`)
    return response.data
  },
  
  async createInvoice(invoice: Partial<Invoice>): Promise<Invoice> {
    const response = await api.post('/invoices', invoice)
    return response.data
  },
  
  async updateInvoice(id: string, invoice: Partial<Invoice>): Promise<Invoice> {
    const response = await api.put(`/invoices/${id}`, invoice)
    return response.data
  },
  
  async deleteInvoice(id: string): Promise<void> {
    await api.delete(`/invoices/${id}`)
  },
  
  async approveInvoice(id: string, comments?: string): Promise<{ message: string; invoice: Invoice }> {
    const response = await api.post(`/invoices/${id}/approve`, null, {
      params: { comments },
    })
    return response.data
  },
  
  async rejectInvoice(id: string, reason: string): Promise<{ message: string; invoice: Invoice }> {
    const response = await api.post(`/invoices/${id}/reject`, null, {
      params: { reason },
    })
    return response.data
  },
  
  async getAuditTrail(id: string): Promise<{ invoice_id: string; audit_trail: { timestamp: string; action: string; user: string; details: string }[] }> {
    const response = await api.get(`/invoices/${id}/audit-trail`)
    return response.data
  },
  
  // File Upload APIs
  async uploadFile(file: File): Promise<FileUploadResponse> {
    const formData = new FormData()
    formData.append('file', file)
    const response = await api.post('/invoices/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },
  
  getFileUrl(fileId: string): string {
    return `${api.defaults.baseURL}/invoices/files/${fileId}`
  },
  
  async deleteFile(fileId: string): Promise<void> {
    await api.delete(`/invoices/files/${fileId}`)
  },
  
  // Draft APIs
  async saveDraft(draft: InvoiceDraft): Promise<Invoice> {
    const response = await api.post('/invoices/draft', draft)
    return response.data
  },
  
  async updateDraft(id: string, draft: InvoiceDraft): Promise<Invoice> {
    const response = await api.put(`/invoices/draft/${id}`, draft)
    return response.data
  },
  
  async submitDraft(id: string): Promise<{ message: string; invoice: Invoice }> {
    const response = await api.post(`/invoices/draft/${id}/submit`)
    return response.data
  },
  
  // Create invoice with file
  async createInvoiceWithFile(invoice: InvoiceDraft, file?: File): Promise<Invoice> {
    const formData = new FormData()
    formData.append('invoice_data', JSON.stringify(invoice))
    if (file) {
      formData.append('file', file)
    }
    const response = await api.post('/invoices/with-file', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },
}
