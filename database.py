import sqlite3


def connect():
    return sqlite3.connect("medical_store.db")


def create_table():
    conn = connect()
    cursor = conn.cursor()

    # PRODUCTS TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        barcode TEXT DEFAULT '',
        batch TEXT DEFAULT '',
        expiry TEXT DEFAULT '',
        quantity INTEGER DEFAULT 0,
        mrp REAL DEFAULT 0,
        selling_price REAL DEFAULT 0,
        supplier TEXT DEFAULT '',
        created_by_ocr INTEGER DEFAULT 0,
        last_updated TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # INDEXES
    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_product_name
    ON products(name)
    """)

    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_product_barcode
    ON products(barcode)
    """)

    # BILLS TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS bills (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_name TEXT,
        customer_phone TEXT,
        total REAL,
        date TEXT,
        pdf_path TEXT
    )
    """)

    # BILL ITEMS
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS bill_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        bill_id INTEGER,
        product_name TEXT,
        price REAL,
        quantity INTEGER,
        total REAL
    )
    """)

    conn.commit()
    conn.close()