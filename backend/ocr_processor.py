"""
OCR Processing Module - Extract text from images and PDFs
"""
import os
from pathlib import Path
from PIL import Image
import pytesseract

# Set Tesseract path for Windows
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


def preprocess_image(image: Image.Image) -> Image.Image:
    """
    Preprocess image for better OCR accuracy
    """
    # Convert to RGB if necessary
    if image.mode != 'RGB':
        image = image.convert('RGB')

    # Convert to grayscale
    image = image.convert('L')

    # Increase contrast (optional enhancement)
    # You can add more preprocessing steps here if needed

    return image


def extract_text_from_image(image_path: str) -> str:
    """
    Extract text from an image file using Tesseract OCR
    """
    try:
        image = Image.open(image_path)
        processed_image = preprocess_image(image)

        # OCR configuration for better invoice extraction
        custom_config = r'--oem 3 --psm 6'

        text = pytesseract.image_to_string(processed_image, config=custom_config)
        return text.strip()
    except Exception as e:
        raise Exception(f"Image OCR error: {str(e)}")


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract text from a PDF file
    """
    try:
        from pdf2image import convert_from_path

        # Convert PDF pages to images
        pages = convert_from_path(pdf_path, dpi=300)

        all_text = []
        for i, page in enumerate(pages):
            processed_page = preprocess_image(page)

            # OCR configuration
            custom_config = r'--oem 3 --psm 6'

            text = pytesseract.image_to_string(processed_page, config=custom_config)
            all_text.append(f"--- Page {i + 1} ---\n{text}")

        return "\n\n".join(all_text).strip()
    except Exception as e:
        raise Exception(f"PDF OCR error: {str(e)}")


def extract_text_from_file(file_path: str) -> str:
    """
    Extract text from either an image or PDF file
    """
    file_ext = Path(file_path).suffix.lower()

    if file_ext in ['.jpg', '.jpeg', '.png']:
        return extract_text_from_image(file_path)
    elif file_ext == '.pdf':
        return extract_text_from_pdf(file_path)
    else:
        raise ValueError(f"Unsupported file type: {file_ext}")


if __name__ == "__main__":
    # Test the OCR processor
    import sys
    if len(sys.argv) > 1:
        text = extract_text_from_file(sys.argv[1])
        print("Extracted Text:")
        print("-" * 50)
        print(text)
