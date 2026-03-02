import { useParams, useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import {
  ArrowLeft,
  FileText,
  Calendar,
  Building2,
  DollarSign,
  CheckCircle,
  XCircle,
  Clock,
  Paperclip,
  History,
} from 'lucide-react'
import { invoiceService } from '../services/invoiceService'
import { formatCurrency, formatDate, formatDateTime, getStatusColor, cn } from '../lib/utils'
import toast from 'react-hot-toast'
import api from '../services/api'

export default function InvoiceDetailPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  
  const { data: invoice, isLoading, refetch } = useQuery({
    queryKey: ['invoice', id],
    queryFn: () => invoiceService.getInvoice(id!),
    enabled: !!id,
  })
  
  const handleDownloadAttachment = async () => {
    if (!id) return
    try {
      const response = await api.get(`/invoices/${id}/attachment`, {
        responseType: 'blob'
      })
      
      // Get filename from content-disposition header or use default
      const contentDisposition = response.headers['content-disposition']
      let filename = 'invoice-attachment.pdf'
      if (contentDisposition) {
        const matches = contentDisposition.match(/filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/)
        if (matches && matches[1]) {
          filename = matches[1].replace(/['"]/g, '')
        }
      }
      
      // Create download link
      const url = window.URL.createObjectURL(new Blob([response.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', filename)
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(url)
      
      toast.success('Attachment downloaded')
    } catch (error) {
      toast.error('Failed to download attachment')
    }
  }
  
  const handleApprove = async () => {
    if (!id) return
    try {
      await invoiceService.approveInvoice(id)
      toast.success('Invoice approved successfully')
      refetch()
    } catch (error) {
      toast.error('Failed to approve invoice')
    }
  }
  
  const handleReject = async () => {
    if (!id) return
    const reason = prompt('Please provide a reason for rejection:')
    if (!reason) return
    
    try {
      await invoiceService.rejectInvoice(id, reason)
      toast.success('Invoice rejected')
      refetch()
    } catch (error) {
      toast.error('Failed to reject invoice')
    }
  }
  
  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="w-8 h-8 border-4 border-primary-600 border-t-transparent rounded-full animate-spin"></div>
      </div>
    )
  }
  
  if (!invoice) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-500">Invoice not found</p>
        <button
          onClick={() => navigate('/invoices')}
          className="mt-4 text-primary-600 hover:underline"
        >
          Back to Invoices
        </button>
      </div>
    )
  }
  
  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <button
            onClick={() => navigate('/invoices')}
            className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
          >
            <ArrowLeft className="w-5 h-5" />
          </button>
          <div>
            <h1 className="text-2xl font-bold text-gray-900">{invoice.invoice_number}</h1>
            <p className="text-gray-500">{invoice.vendor_name}</p>
          </div>
        </div>
        
        {invoice.status === 'pending' || invoice.status === 'in_review' ? (
          <div className="flex items-center gap-3">
            <button
              onClick={handleReject}
              className="flex items-center gap-2 px-4 py-2 border border-red-200 text-red-600 rounded-lg hover:bg-red-50 transition-colors"
            >
              <XCircle className="w-4 h-4" />
              Reject
            </button>
            <button
              onClick={handleApprove}
              className="flex items-center gap-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors"
            >
              <CheckCircle className="w-4 h-4" />
              Approve
            </button>
          </div>
        ) : null}
      </div>
      
      {/* Main Content */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Invoice Details */}
        <div className="lg:col-span-2 space-y-6">
          {/* Summary Card */}
          <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-lg font-semibold text-gray-900">Invoice Details</h2>
              <span className={cn(
                'inline-flex px-3 py-1 rounded-full text-sm font-medium capitalize',
                getStatusColor(invoice.status)
              )}>
                {invoice.status.replace('_', ' ')}
              </span>
            </div>
            
            <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
              <div className="flex items-start gap-3">
                <div className="p-2 bg-blue-50 rounded-lg">
                  <FileText className="w-5 h-5 text-blue-600" />
                </div>
                <div>
                  <p className="text-xs text-gray-500">PO Number</p>
                  <p className="text-sm font-medium text-gray-900">{invoice.po_number || '-'}</p>
                </div>
              </div>
              
              <div className="flex items-start gap-3">
                <div className="p-2 bg-purple-50 rounded-lg">
                  <Calendar className="w-5 h-5 text-purple-600" />
                </div>
                <div>
                  <p className="text-xs text-gray-500">Invoice Date</p>
                  <p className="text-sm font-medium text-gray-900">{formatDate(invoice.invoice_date)}</p>
                </div>
              </div>
              
              <div className="flex items-start gap-3">
                <div className="p-2 bg-orange-50 rounded-lg">
                  <Clock className="w-5 h-5 text-orange-600" />
                </div>
                <div>
                  <p className="text-xs text-gray-500">Due Date</p>
                  <p className="text-sm font-medium text-gray-900">{formatDate(invoice.due_date)}</p>
                </div>
              </div>
              
              <div className="flex items-start gap-3">
                <div className="p-2 bg-green-50 rounded-lg">
                  <Building2 className="w-5 h-5 text-green-600" />
                </div>
                <div>
                  <p className="text-xs text-gray-500">Payment Terms</p>
                  <p className="text-sm font-medium text-gray-900">{invoice.payment_terms || '-'}</p>
                </div>
              </div>
            </div>
            
            {invoice.description && (
              <div className="mt-6 pt-6 border-t border-gray-100">
                <p className="text-xs text-gray-500 mb-1">Description</p>
                <p className="text-sm text-gray-700">{invoice.description}</p>
              </div>
            )}
          </div>
          
          {/* Line Items */}
          <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Line Items</h2>
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-gray-100">
                    <th className="pb-3 text-left text-xs font-medium text-gray-500 uppercase">Description</th>
                    <th className="pb-3 text-right text-xs font-medium text-gray-500 uppercase">Qty</th>
                    <th className="pb-3 text-right text-xs font-medium text-gray-500 uppercase">Unit Price</th>
                    <th className="pb-3 text-right text-xs font-medium text-gray-500 uppercase">Amount</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-50">
                  {invoice.line_items?.map((item, index) => (
                    <tr key={item.id || index}>
                      <td className="py-3">
                        <p className="text-sm text-gray-900">{item.description}</p>
                        {item.gl_account && (
                          <p className="text-xs text-gray-500">GL: {item.gl_account} | CC: {item.cost_center}</p>
                        )}
                      </td>
                      <td className="py-3 text-right text-sm text-gray-600">{item.quantity}</td>
                      <td className="py-3 text-right text-sm text-gray-600">
                        {formatCurrency(item.unit_price)}
                      </td>
                      <td className="py-3 text-right text-sm font-medium text-gray-900">
                        {formatCurrency(item.amount)}
                      </td>
                    </tr>
                  ))}
                </tbody>
                <tfoot>
                  <tr className="border-t border-gray-200">
                    <td colSpan={3} className="pt-4 text-right text-sm text-gray-500">Subtotal</td>
                    <td className="pt-4 text-right text-sm text-gray-900">{formatCurrency(invoice.amount)}</td>
                  </tr>
                  <tr>
                    <td colSpan={3} className="py-1 text-right text-sm text-gray-500">Tax</td>
                    <td className="py-1 text-right text-sm text-gray-900">{formatCurrency(invoice.tax_amount)}</td>
                  </tr>
                  <tr>
                    <td colSpan={3} className="pt-2 text-right text-sm font-semibold text-gray-900">Total</td>
                    <td className="pt-2 text-right text-lg font-bold text-gray-900">
                      {formatCurrency(invoice.total_amount, invoice.currency)}
                    </td>
                  </tr>
                </tfoot>
              </table>
            </div>
          </div>
        </div>
        
        {/* Sidebar */}
        <div className="space-y-6">
          {/* Amount Summary */}
          <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
            <div className="flex items-center gap-3 mb-4">
              <div className="p-2 bg-green-50 rounded-lg">
                <DollarSign className="w-5 h-5 text-green-600" />
              </div>
              <h2 className="text-lg font-semibold text-gray-900">Amount</h2>
            </div>
            <div className="text-3xl font-bold text-gray-900">
              {formatCurrency(invoice.total_amount, invoice.currency)}
            </div>
            <p className="text-sm text-gray-500 mt-1">
              Tax: {formatCurrency(invoice.tax_amount, invoice.currency)}
            </p>
          </div>
          
          {/* Attachments */}
          <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
            <div className="flex items-center gap-3 mb-4">
              <div className="p-2 bg-blue-50 rounded-lg">
                <Paperclip className="w-5 h-5 text-blue-600" />
              </div>
              <h2 className="text-lg font-semibold text-gray-900">Attachments</h2>
            </div>
            {invoice.attachments?.length ? (
              <div className="space-y-2">
                {invoice.attachments.map((att) => (
                  <button
                    key={att.id}
                    onClick={() => handleDownloadAttachment()}
                    className="w-full flex items-center justify-between p-2 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors cursor-pointer"
                  >
                    <div className="flex items-center gap-2">
                      <FileText className="w-4 h-4 text-gray-400" />
                      <span className="text-sm text-gray-700 truncate">{att.filename}</span>
                    </div>
                    <span className="text-xs text-blue-600 hover:underline">Download</span>
                  </button>
                ))}
              </div>
            ) : (
              <p className="text-sm text-gray-500">No attachments</p>
            )}
          </div>
          
          {/* Approval History */}
          <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
            <div className="flex items-center gap-3 mb-4">
              <div className="p-2 bg-purple-50 rounded-lg">
                <History className="w-5 h-5 text-purple-600" />
              </div>
              <h2 className="text-lg font-semibold text-gray-900">History</h2>
            </div>
            {invoice.approval_history?.length ? (
              <div className="space-y-4">
                {invoice.approval_history.map((entry) => (
                  <div key={entry.id} className="flex gap-3">
                    <div className="w-2 h-2 mt-2 bg-gray-300 rounded-full"></div>
                    <div>
                      <p className="text-sm font-medium text-gray-900 capitalize">{entry.action}</p>
                      <p className="text-xs text-gray-500">
                        {entry.user} • {formatDateTime(entry.timestamp)}
                      </p>
                      {entry.comments && (
                        <p className="text-xs text-gray-600 mt-1">{entry.comments}</p>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-gray-500">No history</p>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
