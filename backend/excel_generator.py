"""
Excel Generation Module - Create structured Excel files from invoice data
"""
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.utils import get_column_letter


def style_header_cell(cell):
    """Apply header styling to a cell"""
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    cell.alignment = Alignment(horizontal="center", vertical="center")
    cell.border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )


def style_data_cell(cell, is_number=False):
    """Apply data cell styling"""
    cell.alignment = Alignment(
        horizontal="right" if is_number else "left",
        vertical="center"
    )
    cell.border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )


def format_value(value):
    """Format value for display"""
    if value is None:
        return ""
    return value


def generate_excel(invoice_data: dict, output_path: str):
    """
    Generate an Excel file from structured invoice data

    Args:
        invoice_data: Dictionary containing invoice_summary and line_items
        output_path: Path where the Excel file should be saved
    """
    wb = Workbook()

    # Sheet 1: Invoice Summary
    ws_summary = wb.active
    ws_summary.title = "Invoice Summary"

    # Summary headers
    summary_headers = [
        ("Field", "Value")
    ]

    # Summary data rows
    summary = invoice_data.get("invoice_summary", {})
    summary_rows = [
        ("Invoice Number", format_value(summary.get("invoice_number"))),
        ("Invoice Date", format_value(summary.get("invoice_date"))),
        ("Due Date", format_value(summary.get("due_date"))),
        ("", ""),  # Spacer
        ("SELLER DETAILS", ""),
        ("Seller Name", format_value(summary.get("seller_name"))),
        ("Seller Address", format_value(summary.get("seller_address"))),
        ("Seller GSTIN", format_value(summary.get("seller_gstin"))),
        ("", ""),  # Spacer
        ("BUYER DETAILS", ""),
        ("Buyer Name", format_value(summary.get("buyer_name"))),
        ("Buyer Address", format_value(summary.get("buyer_address"))),
        ("Buyer GSTIN", format_value(summary.get("buyer_gstin"))),
        ("", ""),  # Spacer
        ("AMOUNTS", ""),
        ("Subtotal", format_value(summary.get("subtotal"))),
        ("CGST", format_value(summary.get("cgst"))),
        ("SGST", format_value(summary.get("sgst"))),
        ("IGST", format_value(summary.get("igst"))),
        ("Total Tax", format_value(summary.get("tax_amount"))),
        ("Grand Total", format_value(summary.get("grand_total"))),
        ("Currency", format_value(summary.get("currency"))),
        ("", ""),  # Spacer
        ("OTHER", ""),
        ("Payment Terms", format_value(summary.get("payment_terms"))),
        ("Notes", format_value(summary.get("notes"))),
    ]

    # Write headers
    ws_summary.cell(row=1, column=1, value="Field")
    ws_summary.cell(row=1, column=2, value="Value")
    style_header_cell(ws_summary.cell(row=1, column=1))
    style_header_cell(ws_summary.cell(row=1, column=2))

    # Write summary data
    for i, (field, value) in enumerate(summary_rows, start=2):
        cell_field = ws_summary.cell(row=i, column=1, value=field)
        cell_value = ws_summary.cell(row=i, column=2, value=value)

        # Style section headers differently
        if field in ["SELLER DETAILS", "BUYER DETAILS", "AMOUNTS", "OTHER"]:
            cell_field.font = Font(bold=True, color="4472C4")
        else:
            style_data_cell(cell_field)
            is_number = isinstance(value, (int, float))
            style_data_cell(cell_value, is_number)

    # Adjust column widths for summary sheet
    ws_summary.column_dimensions['A'].width = 20
    ws_summary.column_dimensions['B'].width = 40

    # Sheet 2: Line Items
    ws_items = wb.create_sheet(title="Line Items")

    # Line items headers
    item_headers = [
        "S.No", "Item Name", "HSN Code", "Quantity", "Unit",
        "Unit Price", "Tax %", "Tax Amount", "Line Total"
    ]

    # Write headers
    for col, header in enumerate(item_headers, start=1):
        cell = ws_items.cell(row=1, column=col, value=header)
        style_header_cell(cell)

    # Write line items data
    line_items = invoice_data.get("line_items", [])
    for row_num, item in enumerate(line_items, start=2):
        data = [
            row_num - 1,  # S.No
            format_value(item.get("item_name")),
            format_value(item.get("hsn_code")),
            format_value(item.get("quantity")),
            format_value(item.get("unit")),
            format_value(item.get("unit_price")),
            format_value(item.get("tax_percent")),
            format_value(item.get("tax_amount")),
            format_value(item.get("line_total")),
        ]

        for col, value in enumerate(data, start=1):
            cell = ws_items.cell(row=row_num, column=col, value=value)
            is_number = col in [1, 4, 6, 7, 8, 9]  # Numeric columns
            style_data_cell(cell, is_number)

    # Adjust column widths for items sheet
    column_widths = [6, 35, 12, 10, 8, 12, 8, 12, 12]
    for i, width in enumerate(column_widths, start=1):
        ws_items.column_dimensions[get_column_letter(i)].width = width

    # Add totals row if there are items
    if line_items:
        total_row = len(line_items) + 2
        ws_items.cell(row=total_row, column=1, value="")
        ws_items.cell(row=total_row, column=8, value="Total:")
        ws_items.cell(row=total_row, column=8).font = Font(bold=True)

        # Calculate total from grand_total or sum line items
        grand_total = summary.get("grand_total")
        if grand_total is None:
            grand_total = sum(
                item.get("line_total", 0) or 0
                for item in line_items
            )
        ws_items.cell(row=total_row, column=9, value=grand_total)
        ws_items.cell(row=total_row, column=9).font = Font(bold=True)

    # Save the workbook
    wb.save(output_path)
    return output_path


if __name__ == "__main__":
    # Test with sample data
    sample_data = {
        "invoice_summary": {
            "invoice_number": "INV-2024-001",
            "invoice_date": "2024-01-15",
            "seller_name": "ABC Trading Co.",
            "seller_address": "123 Main Street, Mumbai",
            "seller_gstin": "27AABCU9603R1ZM",
            "buyer_name": "XYZ Enterprises",
            "buyer_address": "456 Park Avenue, Delhi",
            "buyer_gstin": "07AABCU9603R1ZP",
            "subtotal": 2000,
            "cgst": 180,
            "sgst": 180,
            "tax_amount": 360,
            "grand_total": 2360,
            "currency": "INR"
        },
        "line_items": [
            {
                "item_name": "Widget A",
                "quantity": 10,
                "unit": "pcs",
                "unit_price": 100,
                "tax_percent": 18,
                "tax_amount": 180,
                "line_total": 1180
            },
            {
                "item_name": "Widget B",
                "quantity": 5,
                "unit": "pcs",
                "unit_price": 200,
                "tax_percent": 18,
                "tax_amount": 180,
                "line_total": 1180
            }
        ]
    }

    generate_excel(sample_data, "test_invoice.xlsx")
    print("Excel file generated successfully!")
