# InvoicePro

Convert invoice images & PDFs into structured Excel files in seconds.

## Features

- Upload invoice images (JPG, PNG) or PDFs
- AI-powered data extraction using Groq LLM
- Preview extracted data before download
- Generate clean, editable Excel files
- No login required

## Tech Stack

**Backend:**
- Python 3.9+
- FastAPI
- Tesseract OCR
- Groq LLM (llama-3.3-70b-versatile)
- OpenPyXL for Excel generation

**Frontend:**
- React 18
- Vite
- React Dropzone

## Prerequisites

1. **Python 3.9+**
2. **Node.js 18+**
3. **Tesseract OCR** - Required for text extraction
   - Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki
   - Mac: `brew install tesseract`
   - Linux: `sudo apt-get install tesseract-ocr`

4. **Poppler** (for PDF processing)
   - Windows: Download from https://github.com/osber/popplerwindows/releases
   - Mac: `brew install poppler`
   - Linux: `sudo apt-get install poppler-utils`

5. **Groq API Key** - Get from https://console.groq.com

## Setup

### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
copy .env.example .env
# Edit .env and add your GROQ_API_KEY

# Run the server
python main.py
```

The API will be available at http://localhost:8000

### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

The frontend will be available at http://localhost:3000

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Health check |
| `/api/upload` | POST | Upload invoice and get Excel file |
| `/api/extract` | POST | Upload invoice and get JSON data |

## Project Structure

```
InvoicePro/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── ocr_processor.py     # OCR text extraction
│   ├── llm_extractor.py     # Groq LLM integration
│   ├── excel_generator.py   # Excel file generation
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # Main React component
│   │   ├── App.css          # Styles
│   │   ├── main.jsx         # Entry point
│   │   └── index.css        # Global styles
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## Extracted Fields

### Invoice Summary
- Invoice Number
- Invoice Date
- Due Date
- Seller Name, Address, GSTIN
- Buyer Name, Address, GSTIN
- Subtotal, Tax Amount (CGST/SGST/IGST)
- Grand Total
- Currency, Payment Terms

### Line Items
- Item Name
- HSN Code
- Quantity, Unit
- Unit Price
- Tax Percentage, Tax Amount
- Line Total

## License

MIT
