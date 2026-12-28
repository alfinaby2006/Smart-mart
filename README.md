# Smart-mart (SmartMart POS)

A desktop Point-of-Sale (POS) and mini-mart management application built with **Python**, **Tkinter**, **SQLite**, and **ReportLab**.

## Features

### Implemented Modules
- **Dashboard** (`modules/dashboard.py`) — Store overview dashboard loaded automatically on startup.
- **Billing** (`modules/billing.py`) — Search/find products, manage the cart (add, increase/decrease/edit quantity, remove, clear bill), apply discounts, complete sales, and generate receipts.
- **Products** (`modules/products.py`) — Add, list, edit, update, and deactivate products (barcode, category, purchase price, selling price, stock, and low-stock limit).
- **Purchase Entry** (`modules/purchases.py`) — Record supplier purchases with product lookup, editable line items, totals calculation, and purchase saving.
- **Purchase History** (`modules/purchase_history.py`) — Search, filter (Today / This Month / Clear Filters), view summary cards, and inspect detailed purchase records.
- **Sales** (`modules/sales.py`) — View and filter sales history with summary cards, sale item details, and receipt reprinting.

### Planned Modules
The sidebar also includes placeholders (currently displaying a "Coming Soon" notice) for:
- Inventory
- Suppliers
- Customers
- Expenses
- Reports
- Settings

### Database & Receipts
- **SQLite Database** (`database/database.py`) — Stores data in `database/minimart.db` across `products`, `sales`, `sale_items`, `purchases`, and `purchase_items` tables with foreign keys enabled and automatic initialization.
- **PDF Receipt Generation & Printing** (`printing/receipt.py`) — Generates 80mm PDF receipts using ReportLab in `Receipts/` and sends them to the default Windows printer (`os.startfile`).

## Project Structure

```text
Smart_POS/
├── main.py                    # Application entry point and sidebar navigation
├── requirements.txt           # Python dependencies
├── test_setup.py              # Tkinter and SQLite environment test
├── database/
│   ├── database.py            # SQLite schema initialization and connection helper
│   └── minimart.db            # Local SQLite database file
├── modules/
│   ├── billing.py             # Billing / POS screen
│   ├── dashboard.py           # Dashboard screen
│   ├── products.py            # Product management screen
│   ├── purchases.py           # Purchase entry screen
│   ├── purchase_history.py    # Purchase history screen
│   └── sales.py               # Sales history and receipt reprint screen
├── printing/
│   └── receipt.py             # 80mm PDF receipt generator and printer helper
├── OCR_test/
│   ├── ocr_test.py            # Standalone OCR experiment (Tesseract + Pillow)
│   └── *.png / *.jpeg         # Sample supplier bill and cropped row images
└── Receipts/
    └── *.pdf                  # Generated sample PDF receipts
```

## Getting Started

### Prerequisites
- Python 3.x (with `tkinter` and `sqlite3` included)
- Windows (for `os.startfile` PDF receipt printing and `C:/Windows/Fonts/arial.ttf` receipt font; falls back to Helvetica if Arial is unavailable)

### Installation

```bash
# Clone the repository
git clone https://github.com/alfinaby2006/Smart-mart.git
cd Smart-mart

# Create and activate a virtual environment (Windows)
python -m venv .venv
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Dependencies
Listed in `requirements.txt`:
- `reportlab==4.2.5`
- `pyinstaller==5.13.2`

*(Note: The optional standalone script `OCR_test/ocr_test.py` additionally uses `pytesseract`, `Pillow`, and a local Tesseract OCR installation at `C:\Program Files\Tesseract-OCR\tesseract.exe`.)*

### Running the Application

```bash
python main.py
```

The database is initialized automatically on startup via `initialize_database()`.

To verify that Tkinter and SQLite are working in your environment:

```bash
python test_setup.py
```
