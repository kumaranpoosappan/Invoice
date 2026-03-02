import * as pdfjsLib from 'pdfjs-dist'
import { InvoiceDraft } from './invoiceService'

// Set worker source
pdfjsLib.GlobalWorkerOptions.workerSrc = `//cdnjs.cloudflare.com/ajax/libs/pdf.js/${pdfjsLib.version}/pdf.worker.min.js`

export interface ExtractedInvoiceData {
  vendor_name?: string
  vendor_id?: string
  invoice_number?: string
  invoice_date?: string
  due_date?: string
  po_number?: string
  total_amount?: number
  tax_amount?: number
  amount?: number
  currency?: string
  reference?: string
}

// Common patterns for invoice field extraction
const patterns = {
  // Vendor/Supplier patterns
  vendor: [
    /(?:vendor|supplier|from|bill from|sold by)[:\s]*([A-Za-z0-9\s&.,'-]+?)(?:\n|$)/i,
    /^([A-Z][A-Za-z0-9\s&.,'-]{2,50})$/m,
  ],
  
  // Invoice number patterns
  invoiceNumber: [
    /(?:invoice\s*(?:no|number|#|num)?)[:\s#]*([A-Za-z0-9-]+)/i,
    /(?:inv)[:\s#]*([A-Za-z0-9-]+)/i,
    /(?:bill\s*(?:no|number|#)?)[:\s#]*([A-Za-z0-9-]+)/i,
  ],
  
  // Date patterns
  date: [
    /(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4})/,
    /(\d{4}[\/\-\.]\d{1,2}[\/\-\.]\d{1,2})/,
    /([A-Za-z]{3,9}\s+\d{1,2},?\s+\d{4})/i,
  ],
  
  invoiceDate: [
    /(?:invoice\s*date|date\s*of\s*invoice|bill\s*date)[:\s]*(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4})/i,
    /(?:invoice\s*date|date)[:\s]*([A-Za-z]{3,9}\s+\d{1,2},?\s+\d{4})/i,
  ],
  
  dueDate: [
    /(?:due\s*date|payment\s*due|pay\s*by)[:\s]*(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4})/i,
    /(?:due\s*date|due)[:\s]*([A-Za-z]{3,9}\s+\d{1,2},?\s+\d{4})/i,
  ],
  
  // PO Number patterns
  poNumber: [
    /(?:po|purchase\s*order|p\.o\.)[:\s#]*([A-Za-z0-9-]+)/i,
  ],
  
  // Amount patterns
  totalAmount: [
    /(?:total\s*(?:amount|due)?|grand\s*total|amount\s*due|balance\s*due)[:\s]*[$€£¥]?\s*([\d,]+\.?\d*)/i,
    /(?:total)[:\s]*[$€£¥]?\s*([\d,]+\.?\d*)/i,
  ],
  
  taxAmount: [
    /(?:tax|vat|gst|hst)[:\s]*[$€£¥]?\s*([\d,]+\.?\d*)/i,
    /(?:tax\s*amount)[:\s]*[$€£¥]?\s*([\d,]+\.?\d*)/i,
  ],
  
  subtotal: [
    /(?:subtotal|sub\s*total|net\s*amount)[:\s]*[$€£¥]?\s*([\d,]+\.?\d*)/i,
  ],
  
  // Currency patterns
  currency: [
    /[$]([\d,]+)/,  // USD
    /[€]([\d,]+)/,  // EUR
    /[£]([\d,]+)/,  // GBP
    /(?:USD|EUR|GBP|JPY|CNY|INR|CAD|AUD)/i,
  ],
}

function parseAmount(str: string): number {
  if (!str) return 0
  // Remove currency symbols and commas, then parse
  const cleaned = str.replace(/[$€£¥,\s]/g, '')
  return parseFloat(cleaned) || 0
}

function parseDate(str: string): string {
  if (!str) return ''
  
  try {
    // Try to parse various date formats
    const date = new Date(str)
    if (!isNaN(date.getTime())) {
      return date.toISOString().split('T')[0]
    }
    
    // Handle MM/DD/YYYY or DD/MM/YYYY
    const parts = str.split(/[\/\-\.]/)
    if (parts.length === 3) {
      let year = parts[2]
      if (year.length === 2) {
        year = '20' + year
      }
      // Assume MM/DD/YYYY for US format
      return `${year}-${parts[0].padStart(2, '0')}-${parts[1].padStart(2, '0')}`
    }
  } catch {
    // Ignore parsing errors
  }
  
  return ''
}

function detectCurrency(text: string): string {
  if (text.includes('$') || /USD/i.test(text)) return 'USD'
  if (text.includes('€') || /EUR/i.test(text)) return 'EUR'
  if (text.includes('£') || /GBP/i.test(text)) return 'GBP'
  if (text.includes('¥') || /JPY|CNY/i.test(text)) return 'JPY'
  if (/INR|₹/i.test(text)) return 'INR'
  return 'USD' // Default
}

function extractMatch(text: string, patternList: RegExp[]): string {
  for (const pattern of patternList) {
    const match = text.match(pattern)
    if (match && match[1]) {
      return match[1].trim()
    }
  }
  return ''
}

export async function extractTextFromPDF(file: File): Promise<string> {
  const arrayBuffer = await file.arrayBuffer()
  const pdf = await pdfjsLib.getDocument({ data: arrayBuffer }).promise
  
  let fullText = ''
  
  for (let i = 1; i <= pdf.numPages; i++) {
    const page = await pdf.getPage(i)
    const textContent = await page.getTextContent()
    const pageText = textContent.items
      .map((item: unknown) => (item as { str: string }).str)
      .join(' ')
    fullText += pageText + '\n'
  }
  
  return fullText
}

export async function extractInvoiceData(file: File): Promise<ExtractedInvoiceData> {
  try {
    const text = await extractTextFromPDF(file)
    console.log('Extracted PDF text:', text.substring(0, 500)) // Debug log
    
    const extracted: ExtractedInvoiceData = {}
    
    // Extract vendor name
    const vendorMatch = extractMatch(text, patterns.vendor)
    if (vendorMatch) {
      extracted.vendor_name = vendorMatch
    }
    
    // Extract invoice number
    const invoiceNumMatch = extractMatch(text, patterns.invoiceNumber)
    if (invoiceNumMatch) {
      extracted.invoice_number = invoiceNumMatch
      extracted.reference = invoiceNumMatch
    }
    
    // Extract invoice date
    let invoiceDateMatch = extractMatch(text, patterns.invoiceDate)
    if (!invoiceDateMatch) {
      invoiceDateMatch = extractMatch(text, patterns.date)
    }
    if (invoiceDateMatch) {
      extracted.invoice_date = parseDate(invoiceDateMatch)
    }
    
    // Extract due date
    const dueDateMatch = extractMatch(text, patterns.dueDate)
    if (dueDateMatch) {
      extracted.due_date = parseDate(dueDateMatch)
    }
    
    // Extract PO number
    const poMatch = extractMatch(text, patterns.poNumber)
    if (poMatch) {
      extracted.po_number = poMatch
    }
    
    // Extract amounts
    const totalMatch = extractMatch(text, patterns.totalAmount)
    if (totalMatch) {
      extracted.total_amount = parseAmount(totalMatch)
    }
    
    const taxMatch = extractMatch(text, patterns.taxAmount)
    if (taxMatch) {
      extracted.tax_amount = parseAmount(taxMatch)
    }
    
    const subtotalMatch = extractMatch(text, patterns.subtotal)
    if (subtotalMatch) {
      extracted.amount = parseAmount(subtotalMatch)
    } else if (extracted.total_amount && extracted.tax_amount) {
      extracted.amount = extracted.total_amount - extracted.tax_amount
    }
    
    // Detect currency
    extracted.currency = detectCurrency(text)
    
    return extracted
  } catch (error) {
    console.error('Error extracting PDF data:', error)
    return {}
  }
}

export function mapExtractedDataToForm(extracted: ExtractedInvoiceData): Partial<InvoiceDraft> {
  return {
    vendor_name: extracted.vendor_name,
    invoice_date: extracted.invoice_date,
    due_date: extracted.due_date,
    po_number: extracted.po_number,
    reference: extracted.reference || extracted.invoice_number,
    amount: extracted.amount,
    tax_amount: extracted.tax_amount,
    total_amount: extracted.total_amount,
    currency: extracted.currency,
  }
}
