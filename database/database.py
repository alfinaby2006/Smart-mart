
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "minimart.db"


def get_connection():

    connection = sqlite3.connect(DB_PATH)

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():

    connection = get_connection()

    # =====================================
    # PRODUCTS TABLE
    # =====================================

    connection.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            barcode TEXT UNIQUE,
            name TEXT NOT NULL,
            category TEXT,
            purchase_price REAL DEFAULT 0,
            selling_price REAL NOT NULL,
            stock INTEGER DEFAULT 0,
            low_stock_limit INTEGER DEFAULT 5
        )
    """)

    columns = connection.execute(
        "PRAGMA table_info(products)"
    ).fetchall()

    column_names = [column[1] for column in columns]

    if "is_active" not in column_names:

        connection.execute("""
            ALTER TABLE products
            ADD COLUMN is_active INTEGER NOT NULL DEFAULT 1
        """)

    # =====================================
    # SALES TABLE
    # =====================================

    connection.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_number TEXT NOT NULL UNIQUE,
            sale_datetime TEXT NOT NULL,
            subtotal REAL NOT NULL,
            discount REAL NOT NULL DEFAULT 0,
            grand_total REAL NOT NULL,
            payment_method TEXT NOT NULL
        )
    """)

    # =====================================
    # SALE ITEMS TABLE
    # =====================================

    connection.execute("""
        CREATE TABLE IF NOT EXISTS sale_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sale_id INTEGER NOT NULL,
            product_id INTEGER,
            barcode TEXT,
            product_name TEXT NOT NULL,
            unit_price REAL NOT NULL,
            quantity REAL NOT NULL,
            line_total REAL NOT NULL,

            FOREIGN KEY (sale_id)
                REFERENCES sales(id)
                ON DELETE CASCADE
        )
    """)

    connection.execute("""
        CREATE INDEX IF NOT EXISTS idx_sale_items_sale_id
        ON sale_items(sale_id)
    """)

    # =====================================
    # PURCHASES TABLE
    # =====================================

    connection.execute("""
        CREATE TABLE IF NOT EXISTS purchases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            purchase_number TEXT NOT NULL UNIQUE,
            supplier_name TEXT NOT NULL,
            supplier_invoice_number TEXT,
            purchase_datetime TEXT NOT NULL,
            subtotal REAL NOT NULL,
            discount REAL NOT NULL DEFAULT 0,
            grand_total REAL NOT NULL
        )
    """)

    # =====================================
    # PURCHASE ITEMS TABLE
    # =====================================

    connection.execute("""
        CREATE TABLE IF NOT EXISTS purchase_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            purchase_id INTEGER NOT NULL,
            product_id INTEGER,
            product_name TEXT NOT NULL,
            quantity REAL NOT NULL,
            purchase_price REAL NOT NULL,
            selling_price REAL NOT NULL DEFAULT 0,
            line_total REAL NOT NULL,

            FOREIGN KEY (purchase_id)
                REFERENCES purchases(id)
                ON DELETE CASCADE,

            FOREIGN KEY (product_id)
                REFERENCES products(id)
                ON DELETE SET NULL
        )
    """)

    # =====================================
    # SAFE DATABASE UPGRADE
    # =====================================

    purchase_columns = connection.execute(
        "PRAGMA table_info(purchase_items)"
    ).fetchall()

    purchase_column_names = [
        column[1] for column in purchase_columns
    ]

    if "selling_price" not in purchase_column_names:

        connection.execute("""
            ALTER TABLE purchase_items
            ADD COLUMN selling_price REAL NOT NULL DEFAULT 0
        """)

    # =====================================
    # PURCHASE SEARCH INDEX
    # =====================================

    connection.execute("""
        CREATE INDEX IF NOT EXISTS idx_purchase_items_purchase_id
        ON purchase_items(purchase_id)
    """)

    connection.commit()
    connection.close()


if __name__ == "__main__":

    initialize_database()

    print("SmartMart database initialized successfully!")
