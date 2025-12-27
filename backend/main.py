"""
InvoicePro API - Convert invoice images & PDFs to structured Excel files
"""
import os
import uuid
import tempfile
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from dotenv import load_dotenv

from ocr_processor import extract_text_from_file
from llm_extractor import extract_invoice_data
from excel_generator import generate_excel

load_dotenv()

app = FastAPI(
    title="InvoicePro API",
    description="Convert invoice images & PDFs into structured Excel files",
    version="1.0.0"
)

# CORS configuration for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Allowed file types
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".pdf"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@app.get("/")
async def root():
    return {
        "message": "InvoicePro API",
        "version": "1.0.0",
        "endpoints": {
            "upload": "POST /api/upload",
            "health": "GET /api/health"
        }
    }


@app.get("/api/health")
async def health_check():
    return {"status": "healthy"}


@app.post("/api/upload")
async def upload_invoice(file: UploadFile = File(...)):
    """
    Upload an invoice image or PDF and get structured Excel file
    """
    # Validate file extension
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    # Read file content
    content = await file.read()

    # Validate file size
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size: {MAX_FILE_SIZE // (1024*1024)} MB"
        )

    # Create temp file for processing
    temp_dir = tempfile.mkdtemp()
    temp_file_path = os.path.join(temp_dir, f"invoice{file_ext}")

    try:
        # Save uploaded file
        with open(temp_file_path, "wb") as f:
            f.write(content)

        # Step 1: OCR - Extract text from image/PDF
        extracted_text = extract_text_from_file(temp_file_path)

        if not extracted_text or len(extracted_text.strip()) < 10:
            raise HTTPException(
                status_code=422,
                detail="Could not extract text from the document. Please ensure the image is clear."
            )

        # Step 2: LLM - Structure the data using Groq
        invoice_data = extract_invoice_data(extracted_text)

        if not invoice_data:
            raise HTTPException(
                status_code=422,
                detail="Could not extract invoice data. Please try with a clearer image."
            )

        # Step 3: Generate Excel file
        excel_filename = f"invoice_{uuid.uuid4().hex[:8]}.xlsx"
        excel_path = os.path.join(temp_dir, excel_filename)
        generate_excel(invoice_data, excel_path)

        # Return the Excel file
        return FileResponse(
            path=excel_path,
            filename=excel_filename,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": f"attachment; filename={excel_filename}"
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Processing error: {str(e)}"
        )


@app.post("/api/extract")
async def extract_invoice(file: UploadFile = File(...)):
    """
    Upload an invoice and get structured JSON data (for preview)
    """
    # Validate file extension
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    # Read file content
    content = await file.read()

    # Validate file size
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size: {MAX_FILE_SIZE // (1024*1024)} MB"
        )

    # Create temp file for processing
    temp_dir = tempfile.mkdtemp()
    temp_file_path = os.path.join(temp_dir, f"invoice{file_ext}")

    try:
        # Save uploaded file
        with open(temp_file_path, "wb") as f:
            f.write(content)

        # Step 1: OCR - Extract text
        extracted_text = extract_text_from_file(temp_file_path)

        if not extracted_text or len(extracted_text.strip()) < 10:
            raise HTTPException(
                status_code=422,
                detail="Could not extract text from the document."
            )

        # Step 2: LLM - Structure the data
        invoice_data = extract_invoice_data(extracted_text)

        if not invoice_data:
            raise HTTPException(
                status_code=422,
                detail="Could not extract invoice data."
            )

        return {
            "success": True,
            "data": invoice_data
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Processing error: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
