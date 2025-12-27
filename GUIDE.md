# InvoicePro - Technical Guide

## Table of Contents
1. [Overview](#overview)
2. [Problem Statement](#problem-statement)
3. [Tech Stack](#tech-stack)
4. [System Architecture](#system-architecture)
5. [Data Flow](#data-flow)
6. [API Documentation](#api-documentation)
7. [Data Models](#data-models)
8. [Module Breakdown](#module-breakdown)
9. [Setup & Installation](#setup--installation)
10. [Configuration](#configuration)
11. [Security Considerations](#security-considerations)
12. [Future Enhancements](#future-enhancements)

---

## Overview

**InvoicePro** is an AI-powered invoice processing application that converts invoice images and PDFs into structured Excel files. It leverages OCR (Optical Character Recognition) and Large Language Models (LLMs) to extract, structure, and export invoice data automatically.

### Key Features
- Upload invoice images (JPG, PNG) or PDFs
- AI-powered data extraction using Groq LLM
- Preview extracted data before download
- Generate clean, editable Excel files (.xlsx)
- No login required (MVP)
- Processing time < 10 seconds

---

## Problem Statement

Small business owners, accountants, and operations teams frequently receive invoices in image or PDF format. Manual data entry into Excel or accounting systems is:

- **Time-consuming** - Hours spent on repetitive data entry
- **Error-prone** - Human errors in transcription
- **Not scalable** - Volume grows but team size doesn't

### Target Users

```mermaid
mindmap
  root((InvoicePro Users))
    Small Business Owners
      Retail/Trading businesses
      Receives invoices via WhatsApp
      Uses Excel for bookkeeping
      Low tech tolerance
    Accountants/CAs
      Handles multiple clients
      Needs GST-ready data
      Values accuracy
      Requires audit trails
    Operations Teams
      Process vendor invoices
      Manage procurement
      Need bulk processing
```

---

## Tech Stack

### Backend
| Component | Technology | Purpose |
|-----------|------------|---------|
| Framework | FastAPI | High-performance async API |
| OCR Engine | Tesseract (pytesseract) | Text extraction from images |
| PDF Processing | pdf2image + Poppler | Convert PDF pages to images |
| LLM | Groq (llama-3.3-70b-versatile) | Intelligent data structuring |
| Excel Generation | OpenPyXL | Create formatted .xlsx files |
| Runtime | Python 3.9+ | Backend runtime |

### Frontend
| Component | Technology | Purpose |
|-----------|------------|---------|
| Framework | React 18 | UI components |
| Build Tool | Vite | Fast development & bundling |
| File Upload | react-dropzone | Drag & drop file handling |
| HTTP Client | Axios | API communication |
| Styling | CSS3 | Custom styling |

### Infrastructure
```mermaid
graph LR
    subgraph Client
        A[Browser]
    end

    subgraph Frontend
        B[React App<br/>Port 3000]
    end

    subgraph Backend
        C[FastAPI<br/>Port 8000]
        D[Tesseract OCR]
        E[OpenPyXL]
    end

    subgraph External
        F[Groq API]
    end

    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
```

---

## System Architecture

### High-Level Architecture

```mermaid
flowchart TB
    subgraph Client Layer
        UI[React Frontend]
    end

    subgraph API Layer
        API[FastAPI Server]
        CORS[CORS Middleware]
    end

    subgraph Processing Layer
        OCR[OCR Processor]
        LLM[LLM Extractor]
        EXCEL[Excel Generator]
    end

    subgraph External Services
        GROQ[Groq Cloud API]
        TESS[Tesseract Engine]
    end

    subgraph Storage
        TEMP[Temp File Storage]
    end

    UI -->|HTTP/REST| CORS
    CORS --> API
    API --> OCR
    OCR --> TESS
    OCR --> LLM
    LLM -->|API Call| GROQ
    LLM --> EXCEL
    EXCEL --> TEMP
    API -->|File Response| UI
```

### Component Architecture

```mermaid
classDiagram
    class FastAPIApp {
        +upload_invoice()
        +extract_invoice()
        +health_check()
    }

    class OCRProcessor {
        +extract_text_from_file()
        +extract_text_from_image()
        +extract_text_from_pdf()
        +preprocess_image()
    }

    class LLMExtractor {
        +extract_invoice_data()
        +clean_null_values()
        -EXTRACTION_PROMPT
        -client: Groq
    }

    class ExcelGenerator {
        +generate_excel()
        +style_header_cell()
        +style_data_cell()
        +format_value()
    }

    FastAPIApp --> OCRProcessor
    FastAPIApp --> LLMExtractor
    FastAPIApp --> ExcelGenerator
    LLMExtractor --> GroqAPI
```

---

## Data Flow

### Request Processing Flow

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant A as API Server
    participant O as OCR Processor
    participant L as LLM Extractor
    participant G as Groq API
    participant E as Excel Generator

    U->>F: Upload Invoice (image/PDF)
    F->>A: POST /api/upload
    A->>A: Validate file type & size
    A->>O: Process file

    alt Image File
        O->>O: Preprocess image
        O->>O: Run Tesseract OCR
    else PDF File
        O->>O: Convert pages to images
        O->>O: OCR each page
    end

    O->>A: Return extracted text
    A->>L: Structure data
    L->>G: Send prompt with text
    G->>L: Return structured JSON
    L->>A: Return invoice data
    A->>E: Generate Excel
    E->>A: Return file path
    A->>F: Return Excel file
    F->>U: Download Excel
```

### State Flow (Frontend)

```mermaid
stateDiagram-v2
    [*] --> Upload
    Upload --> Processing: File Selected & Extract Clicked
    Processing --> Preview: Data Extracted Successfully
    Processing --> Upload: Error Occurred
    Preview --> Processing: Download Clicked
    Processing --> Done: Excel Generated
    Done --> Upload: Convert Another
    Preview --> Upload: Start Over
```

---

## API Documentation

### Endpoints

#### Health Check
```
GET /api/health
```
**Response:**
```json
{
    "status": "healthy"
}
```

#### Extract Invoice Data (Preview)
```
POST /api/extract
Content-Type: multipart/form-data
```
**Request Body:**
- `file`: Invoice image or PDF (max 10MB)

**Response:**
```json
{
    "success": true,
    "data": {
        "invoice_summary": { ... },
        "line_items": [ ... ]
    }
}
```

#### Upload & Download Excel
```
POST /api/upload
Content-Type: multipart/form-data
```
**Request Body:**
- `file`: Invoice image or PDF (max 10MB)

**Response:**
- Content-Type: `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`
- Binary Excel file

### Error Responses

| Status Code | Description |
|-------------|-------------|
| 400 | Invalid file type or size |
| 422 | Could not extract/process data |
| 500 | Internal server error |

```json
{
    "detail": "Error message describing the issue"
}
```

---

## Data Models

### Invoice Data Structure

```mermaid
erDiagram
    INVOICE_SUMMARY {
        string invoice_number
        string invoice_date
        string due_date
        string seller_name
        string seller_address
        string seller_gstin
        string buyer_name
        string buyer_address
        string buyer_gstin
        float subtotal
        float tax_amount
        float cgst
        float sgst
        float igst
        float grand_total
        string currency
        string payment_terms
        string notes
    }

    LINE_ITEM {
        string item_name
        string hsn_code
        float quantity
        string unit
        float unit_price
        float tax_percent
        float tax_amount
        float line_total
    }

    INVOICE_SUMMARY ||--o{ LINE_ITEM : contains
```

### JSON Schema

```json
{
    "invoice_summary": {
        "invoice_number": "string | null",
        "invoice_date": "string | null",
        "due_date": "string | null",
        "seller_name": "string | null",
        "seller_address": "string | null",
        "seller_gstin": "string | null",
        "buyer_name": "string | null",
        "buyer_address": "string | null",
        "buyer_gstin": "string | null",
        "subtotal": "number | null",
        "tax_amount": "number | null",
        "cgst": "number | null",
        "sgst": "number | null",
        "igst": "number | null",
        "grand_total": "number | null",
        "currency": "string | null",
        "payment_terms": "string | null",
        "notes": "string | null"
    },
    "line_items": [
        {
            "item_name": "string",
            "hsn_code": "string | null",
            "quantity": "number | null",
            "unit": "string | null",
            "unit_price": "number | null",
            "tax_percent": "number | null",
            "tax_amount": "number | null",
            "line_total": "number | null"
        }
    ]
}
```

---

## Module Breakdown

### Backend Modules

```
backend/
├── main.py              # FastAPI application entry point
├── ocr_processor.py     # OCR text extraction
├── llm_extractor.py     # Groq LLM integration
├── excel_generator.py   # Excel file creation
├── requirements.txt     # Python dependencies
└── .env                 # Environment variables
```

#### main.py
- FastAPI application setup
- CORS middleware configuration
- File upload endpoints
- Request validation
- Response handling

#### ocr_processor.py
- Image preprocessing (grayscale conversion)
- Tesseract OCR integration
- PDF to image conversion
- Multi-page PDF handling

#### llm_extractor.py
- Groq client initialization
- Extraction prompt engineering
- JSON response parsing
- Data validation & cleaning

#### excel_generator.py
- Workbook creation with OpenPyXL
- Sheet 1: Invoice Summary
- Sheet 2: Line Items
- Cell styling and formatting
- Column width optimization

### Frontend Structure

```
frontend/
├── src/
│   ├── main.jsx         # React entry point
│   ├── App.jsx          # Main application component
│   ├── App.css          # Component styles
│   └── index.css        # Global styles
├── public/
│   └── favicon.svg      # App icon
├── index.html           # HTML template
├── package.json         # Node dependencies
└── vite.config.js       # Vite configuration
```

---

## Setup & Installation

### Prerequisites

```mermaid
graph LR
    A[Python 3.9+] --> E[Backend]
    B[Node.js 18+] --> F[Frontend]
    C[Tesseract OCR] --> E
    D[Poppler] --> E
    G[Groq API Key] --> E
```

### Installation Steps

#### 1. Clone Repository
```bash
git clone https://github.com/pandeyraunak007/InvoicePro.git
cd InvoicePro
```

#### 2. Install Tesseract OCR
**Windows:**
- Download from: https://github.com/UB-Mannheim/tesseract/wiki
- Install to: `C:\Program Files\Tesseract-OCR\`

**macOS:**
```bash
brew install tesseract
```

**Linux:**
```bash
sudo apt-get install tesseract-ocr
```

#### 3. Install Poppler (for PDF support)
**Windows:**
- Download from: https://github.com/osbornjr/poppler-windows/releases
- Add `bin` folder to PATH

**macOS:**
```bash
brew install poppler
```

**Linux:**
```bash
sudo apt-get install poppler-utils
```

#### 4. Backend Setup
```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt

# Create .env file
echo "GROQ_API_KEY=your_api_key_here" > .env

# Start server
python main.py
```

#### 5. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

#### 6. Access Application
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

---

## Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `GROQ_API_KEY` | Groq API authentication key | Yes |

### Application Constants

| Constant | Value | Location |
|----------|-------|----------|
| `MAX_FILE_SIZE` | 10 MB | `main.py` |
| `ALLOWED_EXTENSIONS` | .jpg, .jpeg, .png, .pdf | `main.py` |
| `LLM_MODEL` | llama-3.3-70b-versatile | `llm_extractor.py` |
| `LLM_TEMPERATURE` | 0.1 | `llm_extractor.py` |
| `OCR_DPI` | 300 | `ocr_processor.py` |

### Tesseract Configuration

```python
# ocr_processor.py
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# OCR Settings
custom_config = r'--oem 3 --psm 6'
# OEM 3: Default, based on what is available
# PSM 6: Assume a single uniform block of text
```

---

## Security Considerations

### Current Implementation (MVP)

```mermaid
flowchart LR
    subgraph Security Measures
        A[No file storage] --> B[Auto-delete after processing]
        C[File type validation] --> D[Extension whitelist]
        E[File size limit] --> F[10 MB max]
        G[No user data stored] --> H[Stateless processing]
    end
```

### Recommendations for Production

| Area | Recommendation |
|------|----------------|
| Authentication | Add JWT-based auth |
| Rate Limiting | Implement per-IP limits |
| File Scanning | Add virus/malware scanning |
| HTTPS | Enable SSL/TLS |
| Input Sanitization | Sanitize all inputs |
| Logging | Add audit logging |
| API Keys | Rotate regularly |

---

## Future Enhancements

### Roadmap

```mermaid
timeline
    title InvoicePro Roadmap

    section Phase 1 - MVP
        Current : File upload
               : OCR processing
               : AI extraction
               : Excel download

    section Phase 2 - Enhanced
        Q1 2025 : User accounts
               : Bulk upload
               : Edit before download
               : GST breakdown

    section Phase 3 - Integrations
        Q2 2025 : Tally integration
               : Zoho Books export
               : WhatsApp upload
               : API access

    section Phase 4 - Enterprise
        Q3 2025 : Team management
               : Custom templates
               : Confidence scoring
               : Audit trails
```

### Planned Features

1. **Multiple Invoice Processing**
   - Upload multiple invoices
   - Single consolidated Excel output

2. **GST Enhancements**
   - CGST/SGST/IGST breakdown
   - GST return format export
   - GSTR-2A matching

3. **Integration Options**
   - Tally Prime export
   - Zoho Books sync
   - QuickBooks integration

4. **Advanced Features**
   - Confidence scoring per field
   - Invoice template learning
   - Duplicate detection
   - Historical analytics

---

## Performance Metrics

### Target KPIs

| Metric | Target | Current |
|--------|--------|---------|
| Processing Time | < 10s | ~5-8s |
| Field Accuracy | ≥ 90% | ~85-92% |
| Success Rate | ≥ 70% | ~75% |
| Repeat Usage (7d) | ≥ 40% | TBD |

### Optimization Strategies

```mermaid
graph TD
    A[Performance Optimization] --> B[Image Preprocessing]
    A --> C[Async Processing]
    A --> D[Caching]
    A --> E[Model Selection]

    B --> B1[Resize large images]
    B --> B2[Contrast enhancement]

    C --> C1[Background jobs]
    C --> C2[Queue system]

    D --> D1[LLM response cache]
    D --> D2[Template matching]

    E --> E1[Faster models for simple invoices]
    E --> E2[Larger models for complex ones]
```

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Tesseract not found | PATH not configured | Set explicit path in `ocr_processor.py` |
| Poor OCR quality | Low image resolution | Use 300+ DPI images |
| LLM timeout | Large document | Reduce image size or split PDF |
| Missing fields | Unclear invoice format | Use clearer scans |
| CORS errors | Frontend/backend mismatch | Check CORS configuration |

### Debug Mode

Enable debug logging:
```python
# main.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

## License

MIT License - See LICENSE file for details.

---

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes
4. Submit a pull request

---

*Built with FastAPI, React, Tesseract OCR, and Groq AI*
