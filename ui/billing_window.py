from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLineEdit, QTableWidget, QTableWidgetItem,
    QLabel, QMessageBox, QHeaderView
)

import os
import sys
import subprocess

from services.inventory_service import InventoryService
from services.billing_service import BillingService
from database import connect


# 🔓 Open PDF
def open_file(path):

    if not os.path.exists(path):
        print("❌ File does not exist:", path)
        return

    try:
        if sys.platform == "win32":
            os.startfile(path)

        elif sys.platform == "darwin":
            subprocess.call(["open", path])

        else:
            subprocess.call(["xdg-open", path])

    except Exception as e:
        print("Error opening file:", e)


class BillingWindow(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Billing System")
        self.setGeometry(150, 150, 950, 550)

        # 🛒 Cart format:
        # [barcode, batch, name, price, qty]
        self.cart = []

        layout = QVBoxLayout()

        # 👤 Customer Details
        self.customer_name = QLineEdit()
        self.customer_phone = QLineEdit()

        self.customer_name.setPlaceholderText("Customer Name")
        self.customer_phone.setPlaceholderText("Phone Number")

        layout.addWidget(self.customer_name)
        layout.addWidget(self.customer_phone)

        # 🔍 Barcode Input
        top_layout = QHBoxLayout()

        self.barcode_input = QLineEdit()
        self.barcode_input.setPlaceholderText("Scan Barcode...")

        self.add_btn = QPushButton("Add")

        top_layout.addWidget(self.barcode_input)
        top_layout.addWidget(self.add_btn)

        layout.addLayout(top_layout)

        # 🛒 Cart Table
        self.table = QTableWidget()

        self.table.setColumnCount(5)

        self.table.setHorizontalHeaderLabels([
            "Name",
            "Batch",
            "Price",
            "Qty",
            "Total"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        layout.addWidget(self.table)

        # 💰 Bottom Layout
        bottom_layout = QHBoxLayout()

        self.total_label = QLabel("Total: ₹0")

        self.checkout_btn = QPushButton("💳 Checkout")

        bottom_layout.addWidget(self.total_label)
        bottom_layout.addWidget(self.checkout_btn)

        layout.addLayout(bottom_layout)

        self.setLayout(layout)

        # 🔗 Events
        self.add_btn.clicked.connect(self.add_to_cart)

        self.barcode_input.returnPressed.connect(
            self.add_to_cart
        )

        self.checkout_btn.clicked.connect(self.checkout)

    # 🔍 Add Product
    def add_to_cart(self):

        barcode = self.barcode_input.text().strip()

        if not barcode:
            return

        try:

            # ✅ Get best batch (FIFO)
            product = InventoryService.get_best_batch(barcode)

            if not product:
                QMessageBox.warning(
                    self,
                    "Error",
                    "Product not found or out of stock"
                )
                return

            name = product[1]
            batch = product[3]
            price = float(product[7])
            stock = int(product[5])

            # ✅ Out of stock check
            if stock <= 0:
                QMessageBox.warning(
                    self,
                    "Out of Stock",
                    "No stock available"
                )
                return

            # ✅ Existing qty in cart
            existing_qty = 0

            for item in self.cart:

                if item[0] == barcode and item[1] == batch:
                    existing_qty = item[4]
                    break

            # ✅ Prevent overselling
            if existing_qty + 1 > stock:

                QMessageBox.warning(
                    self,
                    "Stock Limit",
                    "Cannot add more than available stock"
                )

                return

            # ✅ Update cart
            found = False

            for item in self.cart:

                if item[0] == barcode and item[1] == batch:
                    item[4] += 1
                    found = True
                    break

            if not found:
                self.cart.append([
                    barcode,
                    batch,
                    name,
                    price,
                    1
                ])

            self.update_table()

            self.barcode_input.clear()

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    # 📊 Update Table
    def update_table(self):

        self.table.setRowCount(len(self.cart))

        total = 0

        for row_idx, item in enumerate(self.cart):

            barcode, batch, name, price, qty = item

            row_total = price * qty

            total += row_total

            self.table.setItem(
                row_idx,
                0,
                QTableWidgetItem(name)
            )

            self.table.setItem(
                row_idx,
                1,
                QTableWidgetItem(batch)
            )

            self.table.setItem(
                row_idx,
                2,
                QTableWidgetItem(f"{price:.2f}")
            )

            self.table.setItem(
                row_idx,
                3,
                QTableWidgetItem(str(qty))
            )

            self.table.setItem(
                row_idx,
                4,
                QTableWidgetItem(f"{row_total:.2f}")
            )

        self.total_label.setText(f"Total: ₹{total:.2f}")

    # 💳 Checkout
    def checkout(self):

        if not self.cart:

            QMessageBox.warning(
                self,
                "Empty",
                "Cart is empty"
            )

            return

        customer_name = self.customer_name.text().strip()

        customer_phone = self.customer_phone.text().strip()

        if not customer_name:

            QMessageBox.warning(
                self,
                "Error",
                "Enter customer name"
            )

            return

        try:

            # ✅ Save bill
            bill_id, total = BillingService.save_bill(
                customer_name,
                customer_phone,
                self.cart,
                pdf_path=""
            )

            # ✅ Generate invoice
            file_name = BillingService.generate_invoice(
                bill_id,
                customer_name,
                customer_phone,
                self.cart,
                total
            )

            # ✅ Save PDF path
            conn = connect()

            cursor = conn.cursor()

            cursor.execute(
                "UPDATE bills SET pdf_path=? WHERE id=?",
                (file_name, bill_id)
            )

            conn.commit()
            conn.close()

            # ✅ Reduce stock safely
            for item in self.cart:

                barcode, batch, _, _, qty = item

                product = next(
                    (
                        p for p in InventoryService
                        .get_products_by_barcode(barcode)

                        if p[3] == batch
                    ),
                    None
                )

                if not product:

                    raise Exception(
                        f"Product not found for barcode "
                        f"{barcode}, batch {batch}"
                    )

                current_stock = int(product[5])

                if qty > current_stock:

                    raise Exception(
                        f"Insufficient stock for "
                        f"{product[1]} (Batch {batch})"
                    )

                new_qty = current_stock - qty

                InventoryService.edit_product(
                    barcode,
                    batch,
                    quantity=new_qty
                )

            # ✅ Ask to print/open invoice
            choice = QMessageBox.question(
                self,
                "Print Invoice",
                "Do you want to open/print the invoice?"
            )

            if choice == QMessageBox.Yes:
                open_file(file_name)

            QMessageBox.information(
                self,
                "Success",
                f"Bill generated successfully!\n\n"
                f"Saved as:\n{file_name}"
            )

            # ✅ Reset form
            self.cart.clear()

            self.update_table()

            self.customer_name.clear()

            self.customer_phone.clear()

            self.barcode_input.clear()

        except Exception as e:

            QMessageBox.critical(
                self,
                "Error",
                str(e)
            )