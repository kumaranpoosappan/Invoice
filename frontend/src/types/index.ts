// API Types

export interface User {
  username: string
  email: string
  role: string
  full_name?: string
}

export interface LoginResponse {
  access_token: string
  token_type: string
  user: User
}

export interface Invoice {
  id: string
  invoice_number: string
  vendor_id: string
  vendor_name: string
  invoice_date: string
  due_date: string
  amount: number
  tax_amount: number
  total_amount: number
  currency: string
  status: InvoiceStatus
  payment_terms?: string
  po_number?: string
  description?: string
  source_system?: string
  created_at: string
  updated_at: string
  created_by?: string
  line_items?: InvoiceLineItem[]
  attachments?: Attachment[]
  approval_history?: ApprovalHistory[]
}

export type InvoiceStatus = 
  | 'pending' 
  | 'in_review' 
  | 'approved' 
  | 'rejected' 
  | 'paid' 
  | 'cancelled'

export interface InvoiceLineItem {
  id: string
  description: string
  quantity: number
  unit_price: number
  amount: number
  gl_account?: string
  cost_center?: string
}

export interface Attachment {
  id: string
  filename: string
  file_type: string
  file_size: number
  uploaded_at: string
}

export interface ApprovalHistory {
  id: string
  action: string
  user: string
  timestamp: string
  comments?: string
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

export interface DashboardSummary {
  total_invoices: number
  pending_invoices: number
  approved_invoices: number
  rejected_invoices: number
  draft_invoices: number
  total_amount: number
  pending_amount: number
  approved_amount: number
  currency: string
  last_updated: string
}

export interface KPI {
  id: string
  label: string
  value: number
  unit: string
  trend: number
  trend_direction: 'up' | 'down'
  is_positive: boolean
}

export interface ChartData {
  labels: string[]
  datasets: {
    label: string
    data: number[]
    color: string
  }[]
}

export interface Activity {
  id: number
  type: string
  invoice_number: string
  vendor: string
  amount: number
  user: string
  timestamp: string
}

export interface ExternalSystem {
  id: string
  name: string
  type: string
  status: 'connected' | 'disconnected' | 'error'
  last_sync?: string
}

export interface Report {
  id: string
  name: string
  description: string
  formats: string[]
}
