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
}
