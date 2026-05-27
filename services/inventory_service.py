from inventory import (
    add_product,
    view_products,
    update_product,
    delete_product
)


class InventoryService:

    # ✅ GET ALL PRODUCTS
    @staticmethod
    def get_all_products():
        return view_products()

    # ✅ ADD PRODUCT (batch-aware)
    @staticmethod
    def create_product(name, barcode, batch, expiry, quantity, mrp, selling_price):

        if not name.strip():
            raise ValueError("Product name is required")

        if not barcode.strip():
            raise ValueError("Barcode is required")

        if not batch.strip():
            raise ValueError("Batch is required")

        if quantity < 0:
            raise ValueError("Quantity cannot be negative")

        if mrp < 0 or selling_price < 0:
            raise ValueError("Price cannot be negative")

        if selling_price > mrp:
            raise ValueError("Selling price cannot be greater than MRP")

        # DB handles merge or insert
        add_product(name, barcode, batch, expiry, quantity, mrp, selling_price)

    # ✅ UPDATE PRODUCT (NOW USE BARCODE + BATCH)
    @staticmethod
    def edit_product(barcode, batch, quantity=None, price=None):

        if not barcode:
            raise ValueError("Barcode is required")

        if not batch:
            raise ValueError("Batch is required")

        if quantity is not None and quantity < 0:
            raise ValueError("Quantity cannot be negative")

        if price is not None and price < 0:
            raise ValueError("Price cannot be negative")

        update_product(barcode, batch, quantity, price)

    # ✅ DELETE PRODUCT (NOW USE BARCODE + BATCH)
    @staticmethod
    def remove_product(barcode, batch):
        if not barcode or not batch:
            raise ValueError("Barcode and batch required")

        delete_product(barcode, batch)

    # ✅ SEARCH PRODUCT
    @staticmethod
    def search_products(keyword):
        products = view_products()
        keyword = keyword.lower()

        return [
            p for p in products
            if keyword in str(p[1]).lower() or  # name
               keyword in str(p[2]).lower() or  # barcode
               keyword in str(p[3]).lower()     # batch
        ]

    # ✅ LOW STOCK ALERT
    @staticmethod
    def get_low_stock(threshold=10):
        products = view_products()
        return [p for p in products if p[5] <= threshold]

    # ✅ EXPIRY CHECK
    @staticmethod
    def get_expiring_products():
        from datetime import datetime

        products = view_products()
        today = datetime.today()

        expiring = []

        for p in products:
            try:
                expiry_date = datetime.strptime(p[4], "%Y-%m-%d")

                if 0 <= (expiry_date - today).days <= 30:
                    expiring.append(p)

            except:
                continue

        return expiring

    # ✅ GET PRODUCTS BY BARCODE (FOR BILLING - IMPORTANT)
    @staticmethod
    def get_products_by_barcode(barcode):
        products = view_products()
        return [p for p in products if p[2] == barcode]

    # ✅ GET BEST BATCH (FIFO - EARLIEST EXPIRY)
    @staticmethod
    # ✅ GET BEST BATCH (FIFO - EARLIEST EXPIRY)
    @staticmethod
    def get_best_batch(barcode):

        from datetime import datetime

        products = InventoryService.get_products_by_barcode(barcode)

        valid_products = []

        no_expiry_products = []

        today = datetime.today()

        for p in products:

            stock = p[5]

            expiry_text = str(p[4]).strip()

        # Skip if stock unavailable
            if stock <= 0:
                continue

        # =========================
        # PRODUCTS WITHOUT EXPIRY
        # =========================

            if not expiry_text:

                no_expiry_products.append(p)
                continue

        # =========================
        # PRODUCTS WITH EXPIRY
        # =========================

            try:

                expiry = datetime.strptime(
                expiry_text,
                "%Y-%m-%d"
            )

            # skip expired medicines
                if expiry < today:
                    continue

                valid_products.append((p, expiry))

            except:
            # invalid expiry format
                no_expiry_products.append(p)

    # =========================
    # PRIORITY:
    # 1. VALID EXPIRY PRODUCTS
    # 2. NO EXPIRY PRODUCTS
    # =========================

        if valid_products:

        # FIFO
            valid_products.sort(key=lambda x: x[1])

            return valid_products[0][0]

        if no_expiry_products:

            return no_expiry_products[0]

        return None