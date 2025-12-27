import React, { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import axios from 'axios'
import './App.css'

const API_URL = '/api'

function App() {
  const [file, setFile] = useState(null)
  const [preview, setPreview] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [extractedData, setExtractedData] = useState(null)
  const [step, setStep] = useState('upload') // upload, processing, preview, done

  const onDrop = useCallback((acceptedFiles) => {
    const selectedFile = acceptedFiles[0]
    if (selectedFile) {
      setFile(selectedFile)
      setError(null)
      setExtractedData(null)

      // Create preview for images
      if (selectedFile.type.startsWith('image/')) {
        const reader = new FileReader()
        reader.onload = () => setPreview(reader.result)
        reader.readAsDataURL(selectedFile)
      } else {
        setPreview(null)
      }
    }
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/jpeg': ['.jpg', '.jpeg'],
      'image/png': ['.png'],
      'application/pdf': ['.pdf']
    },
    maxSize: 10 * 1024 * 1024, // 10 MB
    multiple: false
  })

  const handleExtract = async () => {
    if (!file) return

    setLoading(true)
    setError(null)
    setStep('processing')

    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await axios.post(`${API_URL}/extract`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })

      setExtractedData(response.data.data)
      setStep('preview')
    } catch (err) {
      const message = err.response?.data?.detail || 'Failed to process invoice'
      setError(message)
      setStep('upload')
    } finally {
      setLoading(false)
    }
  }

  const handleDownload = async () => {
    if (!file) return

    setLoading(true)
    setError(null)

    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await axios.post(`${API_URL}/upload`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        responseType: 'blob'
      })

      // Create download link
      const url = window.URL.createObjectURL(new Blob([response.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `invoice_${Date.now()}.xlsx`)
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(url)

      setStep('done')
    } catch (err) {
      const message = err.response?.data?.detail || 'Failed to generate Excel'
      setError(message)
    } finally {
      setLoading(false)
    }
  }

  const handleReset = () => {
    setFile(null)
    setPreview(null)
    setExtractedData(null)
    setError(null)
    setStep('upload')
  }

  const formatValue = (value) => {
    if (value === null || value === undefined) return '-'
    if (typeof value === 'number') return value.toLocaleString()
    return value
  }

  return (
    <div className="app">
      <header className="header">
        <div className="logo">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
            <polyline points="14 2 14 8 20 8" />
            <line x1="16" y1="13" x2="8" y2="13" />
            <line x1="16" y1="17" x2="8" y2="17" />
            <polyline points="10 9 9 9 8 9" />
          </svg>
          <span>InvoicePro</span>
        </div>
        <p className="tagline">Convert invoice images & PDFs to Excel in seconds</p>
      </header>

      <main className="main">
        <div className="card">
          {step === 'upload' && (
            <>
              <div
                {...getRootProps()}
                className={`dropzone ${isDragActive ? 'active' : ''} ${file ? 'has-file' : ''}`}
              >
                <input {...getInputProps()} />
                {file ? (
                  <div className="file-info">
                    {preview && <img src={preview} alt="Preview" className="file-preview" />}
                    <div className="file-details">
                      <span className="file-name">{file.name}</span>
                      <span className="file-size">
                        {(file.size / 1024).toFixed(1)} KB
                      </span>
                    </div>
                    <button className="btn-change" onClick={(e) => { e.stopPropagation(); handleReset(); }}>
                      Change file
                    </button>
                  </div>
                ) : (
                  <div className="dropzone-content">
                    <div className="upload-icon">
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                        <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                        <polyline points="17 8 12 3 7 8" />
                        <line x1="12" y1="3" x2="12" y2="15" />
                      </svg>
                    </div>
                    <p className="dropzone-text">
                      {isDragActive
                        ? 'Drop your invoice here...'
                        : 'Drag & drop your invoice, or click to select'}
                    </p>
                    <p className="dropzone-hint">Supports JPG, PNG, PDF (max 10MB)</p>
                  </div>
                )}
              </div>

              {error && <div className="error-message">{error}</div>}

              {file && (
                <button
                  className="btn-primary"
                  onClick={handleExtract}
                  disabled={loading}
                >
                  {loading ? 'Processing...' : 'Extract Invoice Data'}
                </button>
              )}
            </>
          )}

          {step === 'processing' && (
            <div className="processing">
              <div className="spinner"></div>
              <h3>Processing your invoice...</h3>
              <p>Extracting text and structuring data</p>
              <div className="progress-steps">
                <div className="progress-step active">
                  <span className="step-icon">1</span>
                  <span>OCR Processing</span>
                </div>
                <div className="progress-step">
                  <span className="step-icon">2</span>
                  <span>AI Extraction</span>
                </div>
                <div className="progress-step">
                  <span className="step-icon">3</span>
                  <span>Generate Excel</span>
                </div>
              </div>
            </div>
          )}

          {step === 'preview' && extractedData && (
            <div className="preview">
              <h3>Extracted Invoice Data</h3>

              <div className="data-section">
                <h4>Invoice Summary</h4>
                <div className="data-grid">
                  <div className="data-item">
                    <span className="label">Invoice Number</span>
                    <span className="value">{formatValue(extractedData.invoice_summary?.invoice_number)}</span>
                  </div>
                  <div className="data-item">
                    <span className="label">Invoice Date</span>
                    <span className="value">{formatValue(extractedData.invoice_summary?.invoice_date)}</span>
                  </div>
                  <div className="data-item">
                    <span className="label">Seller</span>
                    <span className="value">{formatValue(extractedData.invoice_summary?.seller_name)}</span>
                  </div>
                  <div className="data-item">
                    <span className="label">Buyer</span>
                    <span className="value">{formatValue(extractedData.invoice_summary?.buyer_name)}</span>
                  </div>
                  <div className="data-item highlight">
                    <span className="label">Grand Total</span>
                    <span className="value">
                      {formatValue(extractedData.invoice_summary?.currency || 'INR')}{' '}
                      {formatValue(extractedData.invoice_summary?.grand_total)}
                    </span>
                  </div>
                </div>
              </div>

              {extractedData.line_items?.length > 0 && (
                <div className="data-section">
                  <h4>Line Items ({extractedData.line_items.length})</h4>
                  <div className="items-table">
                    <table>
                      <thead>
                        <tr>
                          <th>Item</th>
                          <th>Qty</th>
                          <th>Price</th>
                          <th>Total</th>
                        </tr>
                      </thead>
                      <tbody>
                        {extractedData.line_items.map((item, index) => (
                          <tr key={index}>
                            <td>{formatValue(item.item_name)}</td>
                            <td>{formatValue(item.quantity)}</td>
                            <td>{formatValue(item.unit_price)}</td>
                            <td>{formatValue(item.line_total)}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}

              {error && <div className="error-message">{error}</div>}

              <div className="button-group">
                <button className="btn-secondary" onClick={handleReset}>
                  Start Over
                </button>
                <button
                  className="btn-primary"
                  onClick={handleDownload}
                  disabled={loading}
                >
                  {loading ? 'Generating...' : 'Download Excel'}
                </button>
              </div>
            </div>
          )}

          {step === 'done' && (
            <div className="success">
              <div className="success-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" />
                  <polyline points="22 4 12 14.01 9 11.01" />
                </svg>
              </div>
              <h3>Excel Downloaded!</h3>
              <p>Your invoice data has been converted to Excel format.</p>
              <button className="btn-primary" onClick={handleReset}>
                Convert Another Invoice
              </button>
            </div>
          )}
        </div>
      </main>

      <footer className="footer">
        <p>InvoicePro - Fast, Simple, Reliable Invoice Processing</p>
      </footer>
    </div>
  )
}

export default App
