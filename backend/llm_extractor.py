"""
LLM Extraction Module - Structure invoice data using Groq
"""
import os
import json
from typing import Optional
from dotenv import load_dotenv

# Load environment variables first
load_dotenv()

from groq import Groq

# Initialize Groq client
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

EXTRACTION_PROMPT = """You are an expert invoice data extractor. Analyze the following invoice text and extract structured data.

IMPORTANT RULES:
1. Extract ONLY what is explicitly present in the text
2. Use null for any field that cannot be found
3. Do NOT hallucinate or guess values
4. Ensure numerical consistency (subtotal + tax should equal total)
5. For line items, extract each product/service separately
6. Dates should be in YYYY-MM-DD format if possible
7. All monetary values should be numbers (not strings)

Extract the following fields:

INVOICE SUMMARY:
- invoice_number: The invoice/bill number
- invoice_date: Date of the invoice
- due_date: Payment due date (if mentioned)
- seller_name: Name of the seller/vendor company
- seller_address: Address of the seller
- seller_gstin: GST number of seller (if present)
- buyer_name: Name of the buyer/customer
- buyer_address: Address of the buyer
- buyer_gstin: GST number of buyer (if present)
- subtotal: Sum before taxes
- tax_amount: Total tax amount
- cgst: Central GST amount (if applicable)
- sgst: State GST amount (if applicable)
- igst: Integrated GST amount (if applicable)
- grand_total: Final total amount
- currency: Currency code (INR, USD, etc.)
- payment_terms: Payment terms if mentioned
- notes: Any additional notes

LINE ITEMS (for each item):
- item_name: Name/description of the item
- hsn_code: HSN/SAC code (if present)
- quantity: Number of units
- unit: Unit of measurement (pcs, kg, etc.)
- unit_price: Price per unit
- tax_percent: Tax percentage for this item
- tax_amount: Tax amount for this item
- line_total: Total for this line (qty * unit_price + tax)

INVOICE TEXT:
{invoice_text}

Respond with ONLY valid JSON in this exact format:
{{
    "invoice_summary": {{
        "invoice_number": "string or null",
        "invoice_date": "string or null",
        "due_date": "string or null",
        "seller_name": "string or null",
        "seller_address": "string or null",
        "seller_gstin": "string or null",
        "buyer_name": "string or null",
        "buyer_address": "string or null",
        "buyer_gstin": "string or null",
        "subtotal": number or null,
        "tax_amount": number or null,
        "cgst": number or null,
        "sgst": number or null,
        "igst": number or null,
        "grand_total": number or null,
        "currency": "string or null",
        "payment_terms": "string or null",
        "notes": "string or null"
    }},
    "line_items": [
        {{
            "item_name": "string",
            "hsn_code": "string or null",
            "quantity": number or null,
            "unit": "string or null",
            "unit_price": number or null,
            "tax_percent": number or null,
            "tax_amount": number or null,
            "line_total": number or null
        }}
    ]
}}"""


def extract_invoice_data(ocr_text: str) -> Optional[dict]:
    """
    Extract structured invoice data from OCR text using Groq LLM
    """
    if not ocr_text or len(ocr_text.strip()) < 10:
        return None

    try:
        prompt = EXTRACTION_PROMPT.format(invoice_text=ocr_text)

        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are a precise data extraction assistant. Only output valid JSON, nothing else."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.1,
            max_tokens=4096,
            response_format={"type": "json_object"}
        )

        response_text = chat_completion.choices[0].message.content

        # Parse the JSON response
        invoice_data = json.loads(response_text)

        # Validate structure
        if "invoice_summary" not in invoice_data:
            invoice_data["invoice_summary"] = {}
        if "line_items" not in invoice_data:
            invoice_data["line_items"] = []

        # Clean up any string "null" values to actual None
        invoice_data = clean_null_values(invoice_data)

        return invoice_data

    except json.JSONDecodeError as e:
        print(f"JSON parsing error: {e}")
        return None
    except Exception as e:
        print(f"LLM extraction error: {e}")
        raise


def clean_null_values(data):
    """
    Recursively clean up string 'null' values to actual None
    """
    if isinstance(data, dict):
        return {k: clean_null_values(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [clean_null_values(item) for item in data]
    elif data == "null" or data == "None":
        return None
    return data


if __name__ == "__main__":
    # Test with sample invoice text
    sample_text = """
    TAX INVOICE
    Invoice No: INV-2024-001
    Date: 15-01-2024

    From:
    ABC Trading Co.
    123 Main Street, Mumbai
    GSTIN: 27AABCU9603R1ZM

    To:
    XYZ Enterprises
    456 Park Avenue, Delhi
    GSTIN: 07AABCU9603R1ZP

    Items:
    1. Widget A - Qty: 10 - Rate: 100 - Amount: 1000
    2. Widget B - Qty: 5 - Rate: 200 - Amount: 1000

    Subtotal: 2000
    CGST (9%): 180
    SGST (9%): 180
    Total: 2360
    """

    result = extract_invoice_data(sample_text)
    print(json.dumps(result, indent=2))
