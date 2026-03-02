import { useState, useEffect, memo } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link, useSearchParams } from 'react-router-dom'
import {
  Search,
  Filter,
  Plus,
  ChevronLeft,
  ChevronRight,
  Eye,
  MoreHorizontal,
  FileEdit,
} from 'lucide-react'
import { invoiceService, InvoiceFilters } from '../services/invoiceService'
import { Invoice } from '../types'
import { formatCurrency, formatDate, getStatusColor, cn } from '../lib/utils'

// Memoized table row component for better performance
const InvoiceRow = memo(function InvoiceRow({ invoice }: { invoice: Invoice }) {
  return (
    <tr className="hover:bg-gray-50 transition-colors">
      <td className="px-6 py-4">
        <div>
          <p className="text-sm font-medium text-gray-900">
            {invoice.invoice_number}
          </p>
          <p className="text-xs text-gray-500">{invoice.po_number || '-'}</p>
        </div>
      </td>
      <td className="px-6 py-4">
        <p className="text-sm text-gray-900">{invoice.vendor_name || '-'}</p>
      </td>
      <td className="px-6 py-4">
        <div>
          <p className="text-sm text-gray-900">{formatDate(invoice.invoice_date)}</p>
          <p className="text-xs text-gray-500">Due: {formatDate(invoice.due_date)}</p>
        </div>
      </td>
      <td className="px-6 py-4">
        <p className="text-sm font-medium text-gray-900">
          {formatCurrency(invoice.total_amount, invoice.currency)}
        </p>
      </td>
      <td className="px-6 py-4">
        <span className={cn(
          'inline-flex px-2.5 py-1 rounded-full text-xs font-medium capitalize',
          getStatusColor(invoice.status)
        )}>
          {invoice.status?.replace('_', ' ') || 'Unknown'}
        </span>
      </td>
      <td className="px-6 py-4">
        <span className="text-xs text-gray-500 bg-gray-100 px-2 py-1 rounded">
          {invoice.source_system || '-'}
        </span>
      </td>
      <td className="px-6 py-4 text-right">
        <div className="flex items-center justify-end gap-2">
          <Link
            to={`/invoices/${invoice.id}`}
            className="p-1.5 text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded transition-colors"
          >
            <Eye className="w-4 h-4" />
          </Link>
          <button className="p-1.5 text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded transition-colors">
            <MoreHorizontal className="w-4 h-4" />
          </button>
        </div>
      </td>
    </tr>
  )
})

export default function InvoicesPage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const initialStatus = searchParams.get('status') || ''
  
  const [filters, setFilters] = useState<InvoiceFilters>({
    page: 1,
    page_size: 20,
    sort_by: 'created_at',
    sort_order: 'desc',
  })
  const [searchTerm, setSearchTerm] = useState('')
  const [statusFilter, setStatusFilter] = useState<string>(initialStatus)
  
  // Update status filter when URL changes
  useEffect(() => {
    const urlStatus = searchParams.get('status') || ''
    if (urlStatus !== statusFilter) {
      setStatusFilter(urlStatus)
    }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [searchParams])
  
  const { data, isLoading, refetch } = useQuery({
    queryKey: ['invoices', filters, statusFilter],
    queryFn: () => invoiceService.getInvoices({
      ...filters,
      search: searchTerm || undefined,
      status: statusFilter || undefined,
    }),
  })
  
  const handleShowDrafts = () => {
    setStatusFilter('draft')
    setSearchParams({ status: 'draft' })
    setFilters((prev) => ({ ...prev, page: 1 }))
  }
  
  const handleClearFilter = () => {
    setStatusFilter('')
    setSearchParams({})
    setFilters((prev) => ({ ...prev, page: 1 }))
  }
  
  const handleSearch = () => {
    setFilters((prev) => ({ ...prev, page: 1 }))
    refetch()
  }
  
  const handlePageChange = (newPage: number) => {
    setFilters((prev) => ({ ...prev, page: newPage }))
  }
  
  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Invoices</h1>
          <p className="text-gray-500 mt-1">Manage and process invoices</p>
        </div>
        <div className="flex items-center gap-3">
          {statusFilter && (
            <button
              onClick={handleClearFilter}
              className="flex items-center gap-2 px-3 py-2 text-sm text-gray-600 hover:text-gray-800 hover:bg-gray-100 rounded-lg transition-colors"
            >
              ✕ Clear Filter
            </button>
          )}
          <Link 
            to="/invoices?status=draft"
            onClick={handleShowDrafts}
            className={cn(
              "flex items-center gap-2 px-4 py-2 border rounded-lg transition-colors",
              statusFilter === 'draft' 
                ? "bg-amber-100 border-amber-300 text-amber-800" 
                : "border-gray-300 text-gray-700 hover:bg-gray-50"
            )}
          >
            <FileEdit className="w-4 h-4" />
            View Drafts
          </Link>
          <Link 
            to="/invoices/new"
            className="flex items-center gap-2 px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
          >
            <Plus className="w-4 h-4" />
            New Invoice
          </Link>
        </div>
      </div>
      
      {/* Filters */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-4">
        <div className="flex flex-col sm:flex-row gap-4">
          {/* Search */}
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
            <input
              type="text"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
              placeholder="Search invoices, vendors, PO numbers..."
              className="w-full pl-10 pr-4 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
          </div>
          
          {/* Status Filter */}
          <select
            value={statusFilter}
            onChange={(e) => {
              setStatusFilter(e.target.value)
              setFilters((prev) => ({ ...prev, page: 1 }))
            }}
            className="px-4 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option value="">All Status</option>
            <option value="draft">Draft</option>
            <option value="pending">Pending</option>
            <option value="in_review">In Review</option>
            <option value="approved">Approved</option>
            <option value="rejected">Rejected</option>
            <option value="paid">Paid</option>
          </select>
          
          {/* Filter Button */}
          <button className="flex items-center gap-2 px-4 py-2 border border-gray-200 rounded-lg text-sm hover:bg-gray-50 transition-colors">
            <Filter className="w-4 h-4" />
            More Filters
          </button>
        </div>
      </div>
      
      {/* Table */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="bg-gray-50 border-b border-gray-100">
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Invoice
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Vendor
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Date
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Amount
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Status
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Source
                </th>
                <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {isLoading ? (
                [...Array(5)].map((_, i) => (
                  <tr key={i}>
                    <td colSpan={7} className="px-6 py-4">
                      <div className="h-4 bg-gray-200 rounded animate-pulse"></div>
                    </td>
                  </tr>
                ))
              ) : data?.items.length === 0 ? (
                <tr>
                  <td colSpan={7} className="px-6 py-12 text-center text-gray-500">
                    No invoices found
                  </td>
                </tr>
              ) : (
                data?.items.map((invoice) => (
                  <InvoiceRow key={invoice.id} invoice={invoice} />
                ))
              )}
            </tbody>
          </table>
        </div>
        
        {/* Pagination */}
        {data && data.total_pages > 1 && (
          <div className="flex items-center justify-between px-6 py-4 border-t border-gray-100">
            <p className="text-sm text-gray-500">
              Showing {(data.page - 1) * data.page_size + 1} to{' '}
              {Math.min(data.page * data.page_size, data.total)} of {data.total} results
            </p>
            <div className="flex items-center gap-2">
              <button
                onClick={() => handlePageChange(data.page - 1)}
                disabled={data.page === 1}
                className="p-2 border border-gray-200 rounded-lg disabled:opacity-50 disabled:cursor-not-allowed hover:bg-gray-50 transition-colors"
              >
                <ChevronLeft className="w-4 h-4" />
              </button>
              <span className="text-sm text-gray-600">
                Page {data.page} of {data.total_pages}
              </span>
              <button
                onClick={() => handlePageChange(data.page + 1)}
                disabled={data.page === data.total_pages}
                className="p-2 border border-gray-200 rounded-lg disabled:opacity-50 disabled:cursor-not-allowed hover:bg-gray-50 transition-colors"
              >
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
