import { useState, useCallback } from 'react'
import { Upload, FileText, ZoomIn, ZoomOut, RotateCw, Download, X } from 'lucide-react'
import { cn } from '../../lib/utils'

interface PDFViewerProps {
  fileUrl?: string
  fileName?: string
  onFileSelect?: (file: File) => void
  showUpload?: boolean
  className?: string
}

export default function PDFViewer({
  fileUrl,
  fileName,
  onFileSelect,
  showUpload = true,
  className
}: PDFViewerProps) {
  const [zoom, setZoom] = useState(100)
  const [rotation, setRotation] = useState(0)
  const [dragOver, setDragOver] = useState(false)
  const [localFile, setLocalFile] = useState<{ url: string; name: string } | null>(null)
  
  const displayUrl = localFile?.url || fileUrl
  const displayName = localFile?.name || fileName
  
  const handleZoomIn = () => setZoom((prev) => Math.min(prev + 25, 200))
  const handleZoomOut = () => setZoom((prev) => Math.max(prev - 25, 50))
  const handleRotate = () => setRotation((prev) => (prev + 90) % 360)
  
  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setDragOver(false)
    
    const files = e.dataTransfer.files
    if (files.length > 0) {
      const file = files[0]
      if (file.type === 'application/pdf' || file.type.startsWith('image/')) {
        setLocalFile({
          url: URL.createObjectURL(file),
          name: file.name
        })
        onFileSelect?.(file)
      }
    }
  }, [onFileSelect])
  
  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault()
    setDragOver(true)
  }
  
  const handleDragLeave = () => {
    setDragOver(false)
  }
  
  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files
    if (files && files.length > 0) {
      const file = files[0]
      if (file.type === 'application/pdf' || file.type.startsWith('image/')) {
        setLocalFile({
          url: URL.createObjectURL(file),
          name: file.name
        })
        onFileSelect?.(file)
      }
    }
  }
  
  const handleClear = () => {
    if (localFile?.url) {
      URL.revokeObjectURL(localFile.url)
    }
    setLocalFile(null)
    setZoom(100)
    setRotation(0)
  }
  
  const handleDownload = () => {
    if (displayUrl) {
      const link = document.createElement('a')
      link.href = displayUrl
      link.download = displayName || 'invoice.pdf'
      link.click()
    }
  }
  
  // If no file is selected and upload is enabled, show upload area
  if (!displayUrl && showUpload) {
    return (
      <div
        className={cn(
          'flex flex-col items-center justify-center h-full border-2 border-dashed rounded-lg transition-colors',
          dragOver ? 'border-primary-500 bg-primary-50' : 'border-gray-300 bg-gray-50',
          className
        )}
        onDrop={handleDrop}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
      >
        <div className="text-center p-8">
          <Upload className="w-16 h-16 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            Upload Invoice Document
          </h3>
          <p className="text-sm text-gray-500 mb-4">
            Drag and drop your PDF or image file here, or click to browse
          </p>
          <label className="inline-flex items-center gap-2 px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 cursor-pointer transition-colors">
            <FileText className="w-4 h-4" />
            Browse Files
            <input
              type="file"
              className="hidden"
              accept=".pdf,image/*"
              onChange={handleFileInput}
            />
          </label>
          <p className="text-xs text-gray-400 mt-4">
            Supported formats: PDF, PNG, JPG
          </p>
        </div>
      </div>
    )
  }
  
  // Show PDF/Image viewer
  return (
    <div className={cn('flex flex-col h-full bg-gray-100 rounded-lg overflow-hidden', className)}>
      {/* Toolbar */}
      <div className="flex items-center justify-between px-4 py-2 bg-white border-b">
        <div className="flex items-center gap-2">
          <FileText className="w-4 h-4 text-gray-500" />
          <span className="text-sm font-medium text-gray-700 truncate max-w-[200px]">
            {displayName || 'Document'}
          </span>
        </div>
        
        <div className="flex items-center gap-2">
          <button
            onClick={handleZoomOut}
            className="p-1.5 text-gray-500 hover:bg-gray-100 rounded transition-colors"
            title="Zoom Out"
          >
            <ZoomOut className="w-4 h-4" />
          </button>
          <span className="text-sm text-gray-600 min-w-[50px] text-center">
            {zoom}%
          </span>
          <button
            onClick={handleZoomIn}
            className="p-1.5 text-gray-500 hover:bg-gray-100 rounded transition-colors"
            title="Zoom In"
          >
            <ZoomIn className="w-4 h-4" />
          </button>
          <button
            onClick={handleRotate}
            className="p-1.5 text-gray-500 hover:bg-gray-100 rounded transition-colors"
            title="Rotate"
          >
            <RotateCw className="w-4 h-4" />
          </button>
          <button
            onClick={handleDownload}
            className="p-1.5 text-gray-500 hover:bg-gray-100 rounded transition-colors"
            title="Download"
          >
            <Download className="w-4 h-4" />
          </button>
          {showUpload && (
            <button
              onClick={handleClear}
              className="p-1.5 text-gray-500 hover:bg-gray-100 rounded transition-colors"
              title="Clear"
            >
              <X className="w-4 h-4" />
            </button>
          )}
        </div>
      </div>
      
      {/* Document Viewer */}
      <div className="flex-1 overflow-auto p-4">
        <div
          className="min-h-full flex items-center justify-center"
          style={{
            transform: `scale(${zoom / 100}) rotate(${rotation}deg)`,
            transformOrigin: 'center center',
            transition: 'transform 0.2s ease-in-out'
          }}
        >
          {displayUrl?.endsWith('.pdf') || displayName?.endsWith('.pdf') ? (
            <iframe
              src={`${displayUrl}#toolbar=0&view=FitH`}
              className="w-full h-[800px] bg-white shadow-lg rounded"
              title="PDF Viewer"
            />
          ) : (
            <img
              src={displayUrl}
              alt={displayName || 'Document'}
              className="max-w-full h-auto shadow-lg rounded"
            />
          )}
        </div>
      </div>
    </div>
  )
}
