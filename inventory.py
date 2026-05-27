from database import connect
from rapidfuzz import process
import uuid


# ADD OR UPDATE PRODUCT
def add_product(
    name,
    barcode="",
    batch="",
    expiry="",
    quantity=0,
    mrp=0,
    selling_price=0,
    supplier="",
    created_by_ocr=0
):

    conn = connect()
    cursor = conn.cursor()

    try:

        # SEARCH EXISTING PRODUCT
        cursor.execute("""
        SELECT id, quantity
        FROM products
        WHERE LOWER(name)=LOWER(?)
        """, (name,))

        existing = cursor.fetchone()

        # UPDATE STOCK IF EXISTS
        if existing:

            product_id = existing[0]
            old_qty = existing[1]

            new_qty = old_qty + quantity

            cursor.execute("""
            UPDATE products
            SET quantity=?,
                mrp=?,
                selling_price=?,
                last_updated=CURRENT_TIMESTAMP
            WHERE id=?
            """, (
                new_qty,
                mrp,
                selling_price,
                product_id
            ))

        else:

            # GENERATE BARCODE IF EMPTY
            if not barcode:
                barcode = f"OCR-{uuid.uuid4().hex[:8]}"

            cursor.execute("""
            INSERT INTO products (
                name,
                barcode,
                batch,
                expiry,
                quantity,
                mrp,
                selling_price,
                supplier,
                created_by_ocr
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                name,
                barcode,
                batch,
                expiry,
                quantity,
                mrp,
                selling_price,
                supplier,
                created_by_ocr
            ))

        conn.commit()

    except Exception as e:
        print("ERROR:", e)

    finally:
        conn.close()


# VIEW PRODUCTS
def view_products():

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT *
    FROM products
    ORDER BY name ASC
    """)

    rows = cursor.fetchall()

    conn.close()

    return rows


# SEARCH PRODUCTS
def search_products(keyword):

    conn = connect()
    cursor = conn.cursor()

    query = f"%{keyword.lower()}%"

    cursor.execute("""
    SELECT *
    FROM products
    WHERE LOWER(name) LIKE ?
       OR LOWER(barcode) LIKE ?
       OR LOWER(batch) LIKE ?
    ORDER BY name ASC
    """, (query, query, query))

    rows = cursor.fetchall()

    conn.close()

    return rows


# UPDATE PRODUCT
def update_product(barcode, batch, quantity=None, price=None):

    conn = connect()
    cursor = conn.cursor()

    if quantity is not None:

        cursor.execute("""
        UPDATE products
        SET quantity=?,
            last_updated=CURRENT_TIMESTAMP
        WHERE barcode=? AND batch=?
        """, (quantity, barcode, batch))

    if price is not None:

        cursor.execute("""
        UPDATE products
        SET selling_price=?,
            last_updated=CURRENT_TIMESTAMP
        WHERE barcode=? AND batch=?
        """, (price, barcode, batch))

    conn.commit()
    conn.close()


# DELETE PRODUCT
def delete_product(barcode, batch):

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    DELETE FROM products
    WHERE barcode=? AND batch=?
    """, (barcode, batch))

    conn.commit()
    conn.close()


# FUZZY MATCH
def find_best_match(name):

    products = view_products()

    medicine_names = [p[1] for p in products]

    match = process.extractOne(
        name,
        medicine_names,
        score_cutoff=75
    )

    return match