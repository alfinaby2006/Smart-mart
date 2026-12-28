
import os
from pathlib import Path
from contextlib import closing

from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from database.database import get_connection


SHOP_NAME = "PRAKRITI MINI MART"
SHOP_PHONE = "9029001321"

PAGE_WIDTH = 80 * mm
MARGIN = 5 * mm
LINE_HEIGHT = 4 * mm

# Save generated receipts in the main project folder.
RECEIPT_FOLDER = Path(__file__).resolve().parent.parent / "Receipts"


def format_quantity(quantity):
    return f"{float(quantity):.3f}".rstrip("0").rstrip(".")


def setup_font():
    """Use Arial when available so product names display correctly."""
    font_path = Path("C:/Windows/Fonts/arial.ttf")

    if font_path.exists():
        if "ReceiptArial" not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(
                TTFont("ReceiptArial", str(font_path))
            )
        return "ReceiptArial"

    return "Helvetica"


def wrap_text(text, font_name, font_size, max_width):
    """Wrap long product names to fit the receipt width."""
    words = str(text).split()
    lines = []
    current_line = ""

    for word in words:
        test_line = f"{current_line} {word}".strip()

        if pdfmetrics.stringWidth(
            test_line, font_name, font_size
        ) <= max_width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = word

    if current_line:
        lines.append(current_line)

    return lines or [""]


def generate_receipt(sale_id):
    """Generate an 80mm PDF receipt for an already-saved sale."""

    with closing(get_connection()) as connection:

        sale = connection.execute(
            """
            SELECT invoice_number, sale_datetime,
                   subtotal, discount, grand_total, payment_method
            FROM sales
            WHERE id = ?
            """,
            (sale_id,)
        ).fetchone()

        if not sale:
            raise ValueError("Sale not found in the database.")

        items = connection.execute(
            """
            SELECT product_name, unit_price, quantity, line_total
            FROM sale_items
            WHERE sale_id = ?
            ORDER BY id
            """,
            (sale_id,)
        ).fetchall()

    if not items:
        raise ValueError("No items found for this sale.")

    invoice, sale_datetime, subtotal, discount, grand_total, payment = sale

    font_name = setup_font()
    font_size = 7
    bold_size = 8
    usable_width = PAGE_WIDTH - (2 * MARGIN)

    # Prepare wrapped product names before calculating receipt height.
    prepared_items = []

    for name, price, quantity, total in items:
        name_lines = wrap_text(
            name, font_name, font_size, usable_width
        )
        prepared_items.append(
            (name_lines, price, quantity, total)
        )

    # Calculate the required receipt length.
    line_count = 17

    for name_lines, price, quantity, total in prepared_items:
        line_count += len(name_lines) + 1

    page_height = (line_count * LINE_HEIGHT) + (12 * mm)

    RECEIPT_FOLDER.mkdir(parents=True, exist_ok=True)

    pdf_path = RECEIPT_FOLDER / f"{invoice}.pdf"

    receipt = canvas.Canvas(
        str(pdf_path),
        pagesize=(PAGE_WIDTH, page_height)
    )

    y = page_height - 6 * mm

    def center_text(text, size=font_size):
        nonlocal y
        receipt.setFont(font_name, size)
        receipt.drawCentredString(PAGE_WIDTH / 2, y, str(text))
        y -= LINE_HEIGHT

    def left_text(text, size=font_size):
        nonlocal y
        receipt.setFont(font_name, size)
        receipt.drawString(MARGIN, y, str(text))
        y -= LINE_HEIGHT

    def separator():
        nonlocal y
        y -= 1 * mm
        receipt.setLineWidth(0.4)
        receipt.line(MARGIN, y, PAGE_WIDTH - MARGIN, y)
        y -= 2 * mm

    # Shop heading
    center_text(SHOP_NAME, 10)
    center_text(f"Phone: {SHOP_PHONE}")
    center_text("CASH BILL", bold_size)

    separator()

    left_text(f"Invoice: {invoice}")
    left_text(f"Date: {sale_datetime}")

    separator()

    # Items
    for name_lines, price, quantity, total in prepared_items:

        for name_line in name_lines:
            left_text(name_line)

        detail = (
            f"{format_quantity(quantity)} x Rs.{price:.2f}"
        )

        receipt.setFont(font_name, font_size)
        receipt.drawString(MARGIN, y, detail)
        receipt.drawRightString(
            PAGE_WIDTH - MARGIN, y, f"Rs.{total:.2f}"
        )
        y -= LINE_HEIGHT

    separator()

    # Bill summary
    left_text(f"Subtotal: Rs.{subtotal:.2f}")
    left_text(f"Discount: Rs.{discount:.2f}")

    y -= 1 * mm
    receipt.setFont(font_name, 10)
    receipt.drawString(MARGIN, y, "GRAND TOTAL")
    receipt.drawRightString(
        PAGE_WIDTH - MARGIN, y, f"Rs.{grand_total:.2f}"
    )
    y -= 6 * mm

    left_text(f"Payment: {payment}")

    separator()

    center_text("THANK YOU!")
    center_text("Visit Again")

    receipt.save()

    return str(pdf_path)


def print_receipt(pdf_path):
    """Send the generated PDF to the Windows default printer."""

    if os.name != "nt":
        raise OSError("Receipt printing is currently configured for Windows.")

    if not Path(pdf_path).exists():
        raise FileNotFoundError("Receipt PDF could not be found.")

    # Windows sends the PDF to the default printer.
    os.startfile(str(pdf_path), "print")

    return True
