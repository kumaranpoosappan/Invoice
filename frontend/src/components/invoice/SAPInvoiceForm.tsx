import { useState, useEffect } from 'react'
import {
  Building2,
  CreditCard,
  DollarSign,
  FileText,
  Hash,
  Package,
  Plus,
  Trash2,
  User,
} from 'lucide-react'
import { InvoiceDraft, InvoiceLineItem } from '../../services/invoiceService'
import { cn } from '../../lib/utils'

interface SAPInvoiceFormProps {
  initialData?: Partial<InvoiceDraft>
  onChange?: (data: InvoiceDraft) => void
  onSubmit?: (data: InvoiceDraft) => void
  onSaveDraft?: (data: InvoiceDraft) => void
  isSubmitting?: boolean
  isSavingDraft?: boolean
}

const initialLineItem: InvoiceLineItem = {
  description: '',
  quantity: 1,
  unit_price: 0,
  amount: 0,
  gl_account: '',
  cost_center: '',
  tax_code: '',
}

export default function SAPInvoiceForm({
  initialData,
  onChange,
  onSubmit,
  onSaveDraft,
  isSubmitting = false,
  isSavingDraft = false,
}: SAPInvoiceFormProps) {
  const [formData, setFormData] = useState<InvoiceDraft>({
    vendor_id: '',
    vendor_name: '',
    invoice_date: new Date().toISOString().split('T')[0],
    document_date: new Date().toISOString().split('T')[0],
    baseline_date: '',
    due_date: '',
    company_code: '',
    business_area: '',
    fiscal_year: new Date().getFullYear().toString(),
    fiscal_period: '',
    amount: 0,
    tax_amount: 0,
    total_amount: 0,
    currency: 'USD',
    payment_terms: '',
    payment_method: '',
    po_number: '',
    reference: '',
    document_header_text: '',
    tax_code: '',
    calculate_tax: true,
    description: '',
    source_system: 'Manual',
    line_items: [{ ...initialLineItem }],
    ...initialData,
  })
  
  // Update form when initialData changes (e.g., from PDF extraction)
  useEffect(() => {
    if (initialData && Object.keys(initialData).length > 0) {
      setFormData((prev) => ({
        ...prev,
        ...initialData,
      }))
    }
  }, [initialData])
  
  // Update parent when form changes
  useEffect(() => {
    onChange?.(formData)
  }, [formData, onChange])
  
  const updateField = <K extends keyof InvoiceDraft>(field: K, value: InvoiceDraft[K]) => {
    setFormData((prev) => ({ ...prev, [field]: value }))
  }
  
  const updateLineItem = (index: number, field: keyof InvoiceLineItem, value: string | number) => {
    const newLineItems = [...(formData.line_items || [])]
    const item = { ...newLineItems[index], [field]: value }
    
    // Auto-calculate amount
    if (field === 'quantity' || field === 'unit_price') {
      item.amount = Number(item.quantity) * Number(item.unit_price)
    }
    
    newLineItems[index] = item
    setFormData((prev) => ({ ...prev, line_items: newLineItems }))
    // Note: totals are recalculated automatically via useEffect
  }
  
  const addLineItem = () => {
    setFormData((prev) => ({
      ...prev,
      line_items: [...(prev.line_items || []), { ...initialLineItem }],
    }))
  }
  
  const removeLineItem = (index: number) => {
    const newLineItems = formData.line_items?.filter((_, i) => i !== index) || []
    setFormData((prev) => ({ ...prev, line_items: newLineItems }))
  }
  
  // Recalculate totals whenever line items or calculate_tax changes
  useEffect(() => {
    const lineItems = formData.line_items || []
    const amount = lineItems.reduce((sum, item) => sum + (item.amount || 0), 0)
    const taxAmount = formData.calculate_tax ? amount * 0.1 : 0 // 10% default tax rate
    const totalAmount = amount + taxAmount
    
    // Only update if values changed to avoid infinite loop
    if (
      formData.amount !== Number(amount.toFixed(2)) ||
      formData.tax_amount !== Number(taxAmount.toFixed(2)) ||
      formData.total_amount !== Number(totalAmount.toFixed(2))
    ) {
      setFormData((prev) => ({
        ...prev,
        amount: Number(amount.toFixed(2)),
        tax_amount: Number(taxAmount.toFixed(2)),
        total_amount: Number(totalAmount.toFixed(2)),
      }))
    }
  }, [formData.line_items, formData.calculate_tax, formData.amount, formData.tax_amount, formData.total_amount])
  
  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    // Ensure amounts are synced before submit
    const lineItems = formData.line_items || []
    const amount = lineItems.reduce((sum, item) => sum + (item.amount || 0), 0)
    const taxAmount = formData.calculate_tax ? amount * 0.1 : 0
    const totalAmount = amount + taxAmount
    
    const finalData = {
      ...formData,
      amount: Number(amount.toFixed(2)),
      tax_amount: Number(taxAmount.toFixed(2)),
      total_amount: Number(totalAmount.toFixed(2)),
    }
    onSubmit?.(finalData)
  }
  
  const handleSaveDraft = () => {
    // Ensure amounts are synced before saving draft
    const lineItems = formData.line_items || []
    const amount = lineItems.reduce((sum, item) => sum + (item.amount || 0), 0)
    const taxAmount = formData.calculate_tax ? amount * 0.1 : 0
    const totalAmount = amount + taxAmount
    
    const finalData = {
      ...formData,
      amount: Number(amount.toFixed(2)),
      tax_amount: Number(taxAmount.toFixed(2)),
      total_amount: Number(totalAmount.toFixed(2)),
    }
    onSaveDraft?.(finalData)
  }
  
  // Currency options
  const currencies = ['USD', 'EUR', 'GBP', 'JPY', 'CNY', 'INR', 'CAD', 'AUD']
  
  // Payment terms options
  const paymentTerms = [
    { value: 'Z000', label: 'Immediate' },
    { value: 'Z015', label: 'Net 15 Days' },
    { value: 'Z030', label: 'Net 30 Days' },
    { value: 'Z045', label: 'Net 45 Days' },
    { value: 'Z060', label: 'Net 60 Days' },
    { value: 'Z090', label: 'Net 90 Days' },
  ]
  
  // Payment method options
  const paymentMethods = [
    { value: 'T', label: 'Bank Transfer' },
    { value: 'C', label: 'Check' },
    { value: 'E', label: 'Electronic' },
    { value: 'S', label: 'Standing Order' },
  ]
  
  // Tax code options
  const taxCodes = [
    { value: 'V0', label: 'No Tax' },
    { value: 'V1', label: 'Standard Rate (10%)' },
    { value: 'V2', label: 'Reduced Rate (5%)' },
    { value: 'V3', label: 'Zero Rate (0%)' },
  ]
  
  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {/* Section: Vendor Information */}
      <div className="bg-white rounded-lg border border-gray-200 p-4">
        <h3 className="flex items-center gap-2 text-lg font-semibold text-gray-900 mb-4">
          <User className="w-5 h-5 text-primary-600" />
          Vendor Information
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Vendor ID <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              value={formData.vendor_id || ''}
              onChange={(e) => updateField('vendor_id', e.target.value)}
              placeholder="e.g., VND-1001"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Vendor Name <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              value={formData.vendor_name || ''}
              onChange={(e) => updateField('vendor_name', e.target.value)}
              placeholder="Enter vendor name"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              required
            />
          </div>
        </div>
      </div>
      
      {/* Section: Document Information */}
      <div className="bg-white rounded-lg border border-gray-200 p-4">
        <h3 className="flex items-center gap-2 text-lg font-semibold text-gray-900 mb-4">
          <FileText className="w-5 h-5 text-primary-600" />
          Document Information
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Invoice Date <span className="text-red-500">*</span>
            </label>
            <input
              type="date"
              value={formData.invoice_date || ''}
              onChange={(e) => updateField('invoice_date', e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Document Date
            </label>
            <input
              type="date"
              value={formData.document_date || ''}
              onChange={(e) => updateField('document_date', e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Baseline Date
            </label>
            <input
              type="date"
              value={formData.baseline_date || ''}
              onChange={(e) => updateField('baseline_date', e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Due Date <span className="text-red-500">*</span>
            </label>
            <input
              type="date"
              value={formData.due_date || ''}
              onChange={(e) => updateField('due_date', e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              PO Number
            </label>
            <input
              type="text"
              value={formData.po_number || ''}
              onChange={(e) => updateField('po_number', e.target.value)}
              placeholder="e.g., PO-12345"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Reference
            </label>
            <input
              type="text"
              value={formData.reference || ''}
              onChange={(e) => updateField('reference', e.target.value)}
              placeholder="External reference"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            />
          </div>
        </div>
        <div className="mt-4">
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Document Header Text
          </label>
          <input
            type="text"
            value={formData.document_header_text || ''}
            onChange={(e) => updateField('document_header_text', e.target.value)}
            placeholder="Invoice description or notes"
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
          />
        </div>
      </div>
      
      {/* Section: SAP Organizational Data */}
      <div className="bg-white rounded-lg border border-gray-200 p-4">
        <h3 className="flex items-center gap-2 text-lg font-semibold text-gray-900 mb-4">
          <Building2 className="w-5 h-5 text-primary-600" />
          SAP Organizational Data
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Company Code
            </label>
            <input
              type="text"
              value={formData.company_code || ''}
              onChange={(e) => updateField('company_code', e.target.value)}
              placeholder="e.g., 1000"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Business Area
            </label>
            <input
              type="text"
              value={formData.business_area || ''}
              onChange={(e) => updateField('business_area', e.target.value)}
              placeholder="e.g., BA01"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Fiscal Year
            </label>
            <input
              type="text"
              value={formData.fiscal_year || ''}
              onChange={(e) => updateField('fiscal_year', e.target.value)}
              placeholder="e.g., 2026"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Posting Period
            </label>
            <input
              type="text"
              value={formData.fiscal_period || ''}
              onChange={(e) => updateField('fiscal_period', e.target.value)}
              placeholder="e.g., 01"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            />
          </div>
        </div>
      </div>
      
      {/* Section: Payment Information */}
      <div className="bg-white rounded-lg border border-gray-200 p-4">
        <h3 className="flex items-center gap-2 text-lg font-semibold text-gray-900 mb-4">
          <CreditCard className="w-5 h-5 text-primary-600" />
          Payment Information
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Payment Terms
            </label>
            <select
              value={formData.payment_terms || ''}
              onChange={(e) => updateField('payment_terms', e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            >
              <option value="">Select payment terms</option>
              {paymentTerms.map((term) => (
                <option key={term.value} value={term.value}>
                  {term.value} - {term.label}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Payment Method
            </label>
            <select
              value={formData.payment_method || ''}
              onChange={(e) => updateField('payment_method', e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            >
              <option value="">Select payment method</option>
              {paymentMethods.map((method) => (
                <option key={method.value} value={method.value}>
                  {method.value} - {method.label}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Currency
            </label>
            <select
              value={formData.currency || 'USD'}
              onChange={(e) => updateField('currency', e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            >
              {currencies.map((currency) => (
                <option key={currency} value={currency}>
                  {currency}
                </option>
              ))}
            </select>
          </div>
        </div>
      </div>
      
      {/* Section: Tax Information */}
      <div className="bg-white rounded-lg border border-gray-200 p-4">
        <h3 className="flex items-center gap-2 text-lg font-semibold text-gray-900 mb-4">
          <Hash className="w-5 h-5 text-primary-600" />
          Tax Information
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Tax Code
            </label>
            <select
              value={formData.tax_code || ''}
              onChange={(e) => updateField('tax_code', e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            >
              <option value="">Select tax code</option>
              {taxCodes.map((code) => (
                <option key={code.value} value={code.value}>
                  {code.value} - {code.label}
                </option>
              ))}
            </select>
          </div>
          <div className="flex items-center">
            <label className="flex items-center gap-2 cursor-pointer">
              <input
                type="checkbox"
                checked={formData.calculate_tax ?? true}
                onChange={(e) => updateField('calculate_tax', e.target.checked)}
                className="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500"
              />
              <span className="text-sm font-medium text-gray-700">Calculate Tax Automatically</span>
            </label>
          </div>
        </div>
      </div>
      
      {/* Section: Line Items */}
      <div className="bg-white rounded-lg border border-gray-200 p-4">
        <div className="flex items-center justify-between mb-4">
          <h3 className="flex items-center gap-2 text-lg font-semibold text-gray-900">
            <Package className="w-5 h-5 text-primary-600" />
            Line Items
          </h3>
          <button
            type="button"
            onClick={addLineItem}
            className="flex items-center gap-1 px-3 py-1.5 text-sm bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
          >
            <Plus className="w-4 h-4" />
            Add Line
          </button>
        </div>
        
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b bg-gray-50">
                <th className="px-2 py-2 text-left font-medium text-gray-700">#</th>
                <th className="px-2 py-2 text-left font-medium text-gray-700">Description</th>
                <th className="px-2 py-2 text-left font-medium text-gray-700">Qty</th>
                <th className="px-2 py-2 text-left font-medium text-gray-700">Unit Price</th>
                <th className="px-2 py-2 text-left font-medium text-gray-700">Amount</th>
                <th className="px-2 py-2 text-left font-medium text-gray-700">G/L Account</th>
                <th className="px-2 py-2 text-left font-medium text-gray-700">Cost Center</th>
                <th className="px-2 py-2 text-left font-medium text-gray-700">Tax Code</th>
                <th className="px-2 py-2"></th>
              </tr>
            </thead>
            <tbody>
              {formData.line_items?.map((item, index) => (
                <tr key={index} className="border-b">
                  <td className="px-2 py-2 text-gray-500">{index + 1}</td>
                  <td className="px-2 py-2">
                    <input
                      type="text"
                      value={item.description}
                      onChange={(e) => updateLineItem(index, 'description', e.target.value)}
                      placeholder="Item description"
                      className="w-full px-2 py-1 border border-gray-300 rounded text-sm focus:ring-1 focus:ring-primary-500"
                    />
                  </td>
                  <td className="px-2 py-2">
                    <input
                      type="number"
                      value={item.quantity}
                      onChange={(e) => updateLineItem(index, 'quantity', parseFloat(e.target.value) || 0)}
                      min="0"
                      step="1"
                      className="w-20 px-2 py-1 border border-gray-300 rounded text-sm focus:ring-1 focus:ring-primary-500"
                    />
                  </td>
                  <td className="px-2 py-2">
                    <input
                      type="number"
                      value={item.unit_price}
                      onChange={(e) => updateLineItem(index, 'unit_price', parseFloat(e.target.value) || 0)}
                      min="0"
                      step="0.01"
                      className="w-24 px-2 py-1 border border-gray-300 rounded text-sm focus:ring-1 focus:ring-primary-500"
                    />
                  </td>
                  <td className="px-2 py-2">
                    <span className="text-gray-900 font-medium">
                      {formData.currency} {item.amount?.toFixed(2) || '0.00'}
                    </span>
                  </td>
                  <td className="px-2 py-2">
                    <input
                      type="text"
                      value={item.gl_account || ''}
                      onChange={(e) => updateLineItem(index, 'gl_account', e.target.value)}
                      placeholder="G/L"
                      className="w-20 px-2 py-1 border border-gray-300 rounded text-sm focus:ring-1 focus:ring-primary-500"
                    />
                  </td>
                  <td className="px-2 py-2">
                    <input
                      type="text"
                      value={item.cost_center || ''}
                      onChange={(e) => updateLineItem(index, 'cost_center', e.target.value)}
                      placeholder="CC"
                      className="w-20 px-2 py-1 border border-gray-300 rounded text-sm focus:ring-1 focus:ring-primary-500"
                    />
                  </td>
                  <td className="px-2 py-2">
                    <select
                      value={item.tax_code || ''}
                      onChange={(e) => updateLineItem(index, 'tax_code', e.target.value)}
                      className="w-20 px-2 py-1 border border-gray-300 rounded text-sm focus:ring-1 focus:ring-primary-500"
                    >
                      <option value="">-</option>
                      {taxCodes.map((code) => (
                        <option key={code.value} value={code.value}>
                          {code.value}
                        </option>
                      ))}
                    </select>
                  </td>
                  <td className="px-2 py-2">
                    {(formData.line_items?.length || 0) > 1 && (
                      <button
                        type="button"
                        onClick={() => removeLineItem(index)}
                        className="p-1 text-red-500 hover:bg-red-50 rounded transition-colors"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
      
      {/* Section: Totals */}
      <div className="bg-white rounded-lg border border-gray-200 p-4">
        <h3 className="flex items-center gap-2 text-lg font-semibold text-gray-900 mb-4">
          <DollarSign className="w-5 h-5 text-primary-600" />
          Amount Summary
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Net Amount
            </label>
            <input
              type="number"
              value={formData.amount || 0}
              onChange={(e) => updateField('amount', parseFloat(e.target.value) || 0)}
              step="0.01"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500 bg-gray-50"
              readOnly
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Tax Amount
            </label>
            <input
              type="number"
              value={formData.tax_amount || 0}
              onChange={(e) => updateField('tax_amount', parseFloat(e.target.value) || 0)}
              step="0.01"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Gross Amount (Total) <span className="text-red-500">*</span>
            </label>
            <input
              type="number"
              value={formData.total_amount || 0}
              onChange={(e) => updateField('total_amount', parseFloat(e.target.value) || 0)}
              step="0.01"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500 font-semibold bg-green-50"
              required
            />
          </div>
        </div>
      </div>
      
      {/* Actions */}
      <div className="flex items-center justify-end gap-4 pt-4">
        <button
          type="button"
          onClick={handleSaveDraft}
          disabled={isSavingDraft}
          className={cn(
            'px-6 py-2.5 border border-gray-300 rounded-lg font-medium transition-colors',
            isSavingDraft
              ? 'bg-gray-100 text-gray-400 cursor-not-allowed'
              : 'bg-white text-gray-700 hover:bg-gray-50'
          )}
        >
          {isSavingDraft ? 'Saving...' : 'Save as Draft'}
        </button>
        <button
          type="submit"
          disabled={isSubmitting}
          className={cn(
            'px-6 py-2.5 rounded-lg font-medium transition-colors',
            isSubmitting
              ? 'bg-primary-400 text-white cursor-not-allowed'
              : 'bg-primary-600 text-white hover:bg-primary-700'
          )}
        >
          {isSubmitting ? 'Submitting...' : 'Submit Invoice'}
        </button>
      </div>
    </form>
  )
}
