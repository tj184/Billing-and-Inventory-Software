from PyQt5.QtWidgets import (
    QDialog, QFormLayout, QLineEdit,
    QPushButton, QMessageBox
)

from services.inventory_service import InventoryService


class AddProductDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Add Product")

        layout = QFormLayout()

        self.name = QLineEdit()
        self.barcode = QLineEdit()
        self.batch = QLineEdit()
        self.expiry = QLineEdit()
        self.quantity = QLineEdit()
        self.mrp = QLineEdit()
        self.selling_price = QLineEdit()

        # Placeholder hints
        self.expiry.setPlaceholderText("YYYY-MM-DD")
        self.quantity.setPlaceholderText("e.g. 10")

        layout.addRow("Name", self.name)
        layout.addRow("Barcode (Scan)", self.barcode)
        layout.addRow("Batch", self.batch)
        layout.addRow("Expiry", self.expiry)
        layout.addRow("Quantity", self.quantity)
        layout.addRow("MRP", self.mrp)
        layout.addRow("Selling Price", self.selling_price)

        self.save_btn = QPushButton("💾 Save Product")
        layout.addRow(self.save_btn)

        self.setLayout(layout)

        self.save_btn.clicked.connect(self.save_product)

    def save_product(self):
        try:
            InventoryService.create_product(
                self.name.text(),
                self.barcode.text(),
                self.batch.text(),
                self.expiry.text(),
                int(self.quantity.text()),
                float(self.mrp.text()),
                float(self.selling_price.text())
            )

            QMessageBox.information(self, "Success", "Product added successfully")
            self.accept()

        except ValueError as ve:
            QMessageBox.warning(self, "Validation Error", str(ve))

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))