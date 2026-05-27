# =========================
# import_bill_dialog.py
# =========================

from PyQt5.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QPushButton,
    QFileDialog,
    QMessageBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView
)

from services.ocr_service import OCRService
from inventory import add_product


class ImportBillDialog(QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.setWindowTitle("Import Purchase Bill")
        self.resize(1100, 600)

        layout = QVBoxLayout()

        self.upload_btn = QPushButton("📤 Upload Bill")

        self.table = QTableWidget()

        # =========================
        # UPDATED COLUMNS
        # =========================

        self.table.setColumnCount(7)

        self.table.setHorizontalHeaderLabels([
            "Medicine Name",
            "Quantity",
            "MRP",
            "Batch",
            "Expiry",
            "Barcode",
            "Status"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        self.import_btn = QPushButton(
            "✅ Approve & Update Inventory"
        )

        layout.addWidget(self.upload_btn)
        layout.addWidget(self.table)
        layout.addWidget(self.import_btn)

        self.setLayout(layout)

        self.upload_btn.clicked.connect(
            self.upload_bill
        )

        self.import_btn.clicked.connect(
            self.import_products
        )

        self.products = []

    # =========================
    # Upload Bill
    # =========================
    def upload_bill(self):

        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Bill",
            "",
            "Images (*.png *.jpg *.jpeg)"
        )

        if not path:
            return

        try:

            medicines = OCRService.extract_medicines_from_image(
                path
            )

            self.products = medicines

            self.populate_table()

            QMessageBox.information(
                self,
                "Success",
                f"{len(medicines)} medicines extracted"
            )

        except Exception as e:

            QMessageBox.critical(
                self,
                "Error",
                str(e)
            )

    # =========================
    # Populate Table
    # =========================
    def populate_table(self):

        self.table.setRowCount(len(self.products))

        for row, item in enumerate(self.products):

            self.table.setItem(
                row,
                0,
                QTableWidgetItem(
                    str(item.get("name", ""))
                )
            )

            self.table.setItem(
                row,
                1,
                QTableWidgetItem(
                    str(item.get("quantity", 1))
                )
            )

            self.table.setItem(
                row,
                2,
                QTableWidgetItem(
                    str(item.get("mrp", 0))
                )
            )

            self.table.setItem(
                row,
                3,
                QTableWidgetItem(
                    str(item.get("batch", ""))
                )
            )

            # =========================
            # EXPIRY COLUMN
            # =========================

            self.table.setItem(
                row,
                4,
                QTableWidgetItem(
                    str(item.get("expiry", ""))
                )
            )

            self.table.setItem(
                row,
                5,
                QTableWidgetItem(
                    str(item.get("barcode", ""))
                )
            )

            self.table.setItem(
                row,
                6,
                QTableWidgetItem("READY")
            )

    # =========================
    # Import Products
    # =========================
    def import_products(self):

        try:

            for row in range(self.table.rowCount()):

                name = self.get_cell(row, 0)

                quantity = int(
                    self.get_cell(row, 1) or 1
                )

                mrp = float(
                    self.get_cell(row, 2) or 0
                )

                batch = self.get_cell(row, 3)

                expiry = self.get_cell(row, 4)

                barcode = self.get_cell(row, 5)

                if not name:
                    continue

                add_product(
                    name=name,
                    barcode=barcode,
                    batch=batch,
                    expiry=expiry,
                    quantity=quantity,
                    mrp=mrp,
                    selling_price=mrp
                )

            QMessageBox.information(
                self,
                "Success",
                "Inventory updated successfully"
            )

            self.accept()

        except Exception as e:

            QMessageBox.critical(
                self,
                "Error",
                str(e)
            )

    # =========================
    # Safe Cell Reader
    # =========================
    def get_cell(self, row, col):

        item = self.table.item(row, col)

        if item:
            return item.text().strip()

        return ""