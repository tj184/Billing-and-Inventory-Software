from PyQt5.QtWidgets import (
    QDialog,
    QFormLayout,
    QLineEdit,
    QPushButton,
    QMessageBox
)

from services.inventory_service import InventoryService


class UpdateProductDialog(QDialog):

    def __init__(self, product_data, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Update Product")

        # Product structure:
        # (id, name, barcode, batch, expiry, quantity, mrp, selling_price)
        self.product = product_data

        layout = QFormLayout()

        # 🔒 Readonly Fields
        self.name = QLineEdit(self.product[1])
        self.name.setReadOnly(True)

        self.barcode = QLineEdit(self.product[2])
        self.barcode.setReadOnly(True)

        self.batch = QLineEdit(self.product[3])
        self.batch.setReadOnly(True)

        self.expiry = QLineEdit(self.product[4])
        self.expiry.setReadOnly(True)

        # ✏ Editable Fields
        self.quantity = QLineEdit(str(self.product[5]))
        self.mrp = QLineEdit(str(self.product[6]))
        self.selling_price = QLineEdit(str(self.product[7]))

        # Placeholders
        self.quantity.setPlaceholderText("Enter Quantity")
        self.mrp.setPlaceholderText("Enter MRP")
        self.selling_price.setPlaceholderText("Enter Selling Price")

        # Add fields to layout
        layout.addRow("Name", self.name)
        layout.addRow("Barcode", self.barcode)
        layout.addRow("Batch", self.batch)
        layout.addRow("Expiry", self.expiry)
        layout.addRow("Quantity", self.quantity)
        layout.addRow("MRP", self.mrp)
        layout.addRow("Selling Price", self.selling_price)

        # Button
        self.update_btn = QPushButton("✏️ Update Product")
        layout.addRow(self.update_btn)

        self.setLayout(layout)

        # Event
        self.update_btn.clicked.connect(self.update_product)

    # ✅ Update Product
    def update_product(self):
        try:
            barcode = self.product[2]
            batch = self.product[3]

            quantity = int(self.quantity.text())
            mrp = float(self.mrp.text())
            selling_price = float(self.selling_price.text())

            # Validation
            if quantity < 0:
                raise ValueError("Quantity cannot be negative")

            if mrp < 0 or selling_price < 0:
                raise ValueError("Price cannot be negative")

            if selling_price > mrp:
                raise ValueError("Selling price cannot be greater than MRP")

            # ✅ Update quantity + selling price
            InventoryService.edit_product(
                barcode=barcode,
                batch=batch,
                quantity=quantity,
                price=selling_price
            )

            QMessageBox.information(
                self,
                "Success",
                "Product updated successfully!"
            )

            self.accept()

        except ValueError as ve:
            QMessageBox.warning(
                self,
                "Validation Error",
                str(ve)
            )

        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                str(e)
            )