import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { ArrowLeft, CheckCircle, AlertCircle, Loader2 } from 'lucide-react'
import PDFViewer from '../components/invoice/PDFViewer'
import SAPInvoiceForm from '../components/invoice/SAPInvoiceForm'
import { invoiceService, InvoiceDraft } from '../services/invoiceService'
import { extractInvoiceData, mapExtractedDataToForm } from '../services/pdfExtractService'

export default function CreateInvoicePage() {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [uploadedFile, setUploadedFile] = useState<File | null>(null)
  const [extractedData, setExtractedData] = useState<Partial<InvoiceDraft>>({})
  const [isExtracting, setIsExtracting] = useState(false)
  const [notification, setNotification] = useState<{
    type: 'success' | 'error' | 'info'
    message: string
  } | null>(null)
  
  // Submit mutation
  const submitMutation = useMutation({
    mutationFn: async (data: InvoiceDraft) => {
      return invoiceService.createInvoiceWithFile(data, uploadedFile || undefined)
    },
    onSuccess: (invoice) => {
      // Invalidate both invoices and dashboard queries to update counts
      queryClient.invalidateQueries({ queryKey: ['invoices'] })
      queryClient.invalidateQueries({ queryKey: ['dashboard-summary'] })
      queryClient.invalidateQueries({ queryKey: ['invoice-by-status'] })
      setNotification({
        type: 'success',
        message: `Invoice ${invoice.invoice_number} created successfully!`,
      })
      setTimeout(() => {
        navigate('/invoices')
      }, 2000)
    },
    onError: (error: Error) => {
      setNotification({
        type: 'error',
        message: `Failed to create invoice: ${error.message}`,
      })
    },
  })
  
  // Draft mutation
  const draftMutation = useMutation({
    mutationFn: async (data: InvoiceDraft) => {
      // Add file info if available
      const draftData = { ...data, is_draft: true }
      return invoiceService.createInvoiceWithFile(draftData, uploadedFile || undefined)
    },
    onSuccess: (invoice) => {
      // Invalidate both invoices and dashboard queries to update counts
      queryClient.invalidateQueries({ queryKey: ['invoices'] })
      queryClient.invalidateQueries({ queryKey: ['dashboard-summary'] })
      queryClient.invalidateQueries({ queryKey: ['invoice-by-status'] })
      setNotification({
        type: 'success',
        message: `Draft ${invoice.invoice_number} saved successfully!`,
      })
      // Navigate to invoices page after short delay
      setTimeout(() => {
        navigate('/invoices?status=draft')
      }, 1500)
    },
    onError: (error: Error) => {
      setNotification({
        type: 'error',
        message: `Failed to save draft: ${error.message}`,
      })
    },
  })
  
  const handleFileSelect = async (file: File) => {
    setUploadedFile(file)
    
    // Extract data from PDF
    if (file.type === 'application/pdf') {
      setIsExtracting(true)
      setNotification({
        type: 'info',
        message: 'Extracting invoice data from PDF...',
      })
      
      try {
        const extracted = await extractInvoiceData(file)
        const formData = mapExtractedDataToForm(extracted)
        setExtractedData(formData)
        
        const fieldsFound = Object.keys(formData).filter(k => formData[k as keyof typeof formData]).length
        
        if (fieldsFound > 0) {
          setNotification({
            type: 'success',
            message: `Extracted ${fieldsFound} field(s) from PDF. Review and complete the form.`,
          })
        } else {
          setNotification({
            type: 'info',
            message: 'No data could be extracted. Please fill in the form manually.',
          })
        }
      } catch (error) {
        console.error('PDF extraction error:', error)
        setNotification({
          type: 'error',
          message: 'Failed to extract data from PDF. Please fill in manually.',
        })
      } finally {
        setIsExtracting(false)
      }
    }
  }
  
  const handleFormChange = (_data: InvoiceDraft) => {
    // Form data is managed internally by the form component
    // This callback can be used for preview or validation
  }
  
  const handleSubmit = (data: InvoiceDraft) => {
    submitMutation.mutate(data)
  }
  
  const handleSaveDraft = (data: InvoiceDraft) => {
    draftMutation.mutate(data)
  }
  
  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-4">
          <Link
            to="/invoices"
            className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
          >
            <ArrowLeft className="w-5 h-5 text-gray-600" />
          </Link>
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Create Invoice</h1>
            <p className="text-gray-500 text-sm mt-1">
              Upload invoice document and fill in SAP posting details
            </p>
          </div>
        </div>
      </div>
      
      {/* Notification */}
      {notification && (
        <div
          className={`mb-4 p-4 rounded-lg flex items-center gap-3 ${
            notification.type === 'success'
              ? 'bg-green-50 border border-green-200 text-green-800'
              : notification.type === 'info'
              ? 'bg-blue-50 border border-blue-200 text-blue-800'
              : 'bg-red-50 border border-red-200 text-red-800'
          }`}
        >
          {notification.type === 'success' ? (
            <CheckCircle className="w-5 h-5 text-green-500" />
          ) : notification.type === 'info' ? (
            isExtracting ? (
              <Loader2 className="w-5 h-5 text-blue-500 animate-spin" />
            ) : (
              <AlertCircle className="w-5 h-5 text-blue-500" />
            )
          ) : (
            <AlertCircle className="w-5 h-5 text-red-500" />
          )}
          <span>{notification.message}</span>
          <button
            onClick={() => setNotification(null)}
            className="ml-auto text-sm hover:underline"
          >
            Dismiss
          </button>
        </div>
      )}
      
      {/* Main Content - Split Layout */}
      <div className="flex-1 grid grid-cols-1 lg:grid-cols-2 gap-6 min-h-0">
        {/* Left Side - SAP Invoice Form */}
        <div className="overflow-auto bg-gray-50 rounded-xl p-4">
          <SAPInvoiceForm
            initialData={extractedData}
            onChange={handleFormChange}
            onSubmit={handleSubmit}
            onSaveDraft={handleSaveDraft}
            isSubmitting={submitMutation.isPending}
            isSavingDraft={draftMutation.isPending}
          />
        </div>
        
        {/* Right Side - PDF Viewer */}
        <div className="bg-gray-50 rounded-xl p-4 min-h-[600px]">
          <PDFViewer
            onFileSelect={handleFileSelect}
            showUpload={true}
            className="h-full"
          />
        </div>
      </div>
    </div>
  )
}
