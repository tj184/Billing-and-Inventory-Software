from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QHBoxLayout, QMessageBox,
    QHeaderView, QLineEdit
)

from services.inventory_service import InventoryService
from ui.add_product_dialog import AddProductDialog
from ui.update_product_dialog import UpdateProductDialog
from ui.billing_window import BillingWindow
from ui.billing_history_window import BillingHistoryWindow
from ui.alerts_window import AlertsWindow
from ui.import_bill_dialog import ImportBillDialog

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Medical Inventory System")
        self.setGeometry(100, 100, 1100, 600)

        layout = QVBoxLayout()

        # 🔘 Buttons
        btn_layout = QHBoxLayout()

        self.add_btn = QPushButton("➕ Add Product")
        self.delete_btn = QPushButton("🗑 Delete Product")
        self.refresh_btn = QPushButton("🔄 Refresh")
        self.billing_btn = QPushButton("💰 Billing")
        self.history_btn = QPushButton("📊 Billing History")
        self.alert_btn = QPushButton("⚠ Alerts")

        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.delete_btn)
        btn_layout.addWidget(self.refresh_btn)
        btn_layout.addWidget(self.billing_btn)
        btn_layout.addWidget(self.history_btn)
        
        btn_layout.addWidget(self.alert_btn)

        layout.addLayout(btn_layout)

        # 🔍 Search Bar
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Search by name / barcode / batch...")
        layout.addWidget(self.search_input)

        # 📊 Table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "ID", "Name", "Barcode", "Batch",
            "Expiry", "Qty", "MRP", "Selling Price"
        ])

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(self.table.SelectRows)

        layout.addWidget(self.table)
        self.setLayout(layout)
        self.import_bill_btn = QPushButton(" Import Purchase Bill")
        btn_layout.addWidget(self.import_bill_btn)

        # 🔗 Events
        self.add_btn.clicked.connect(self.open_add_dialog)
        self.delete_btn.clicked.connect(self.delete_selected)
        self.refresh_btn.clicked.connect(self.load_data)
        self.billing_btn.clicked.connect(self.open_billing)
        self.history_btn.clicked.connect(self.open_history)

        self.search_input.textChanged.connect(self.search_products)
        self.table.cellDoubleClicked.connect(self.open_update_dialog)
        self.alert_btn.clicked.connect(self.open_alerts)
        self.import_bill_btn.clicked.connect(self.open_import_bill)

        self.load_data()

    # 📥 Load Data
    def load_data(self):
        try:
            data = InventoryService.get_all_products()
            self.populate_table(data)
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    # 🔍 Search
    def search_products(self):
        try:
            keyword = self.search_input.text().strip()

            if not keyword:
                self.load_data()
                return

            data = InventoryService.search_products(keyword)
            self.populate_table(data)

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    # 📊 Populate Table
    def populate_table(self, data):
        self.table.setRowCount(len(data))

        for row_idx, row in enumerate(data):
            for col_idx, value in enumerate(row):
                self.table.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))

    # ✏️ Update Dialog
    def open_update_dialog(self, row, column):
        try:
            product_data = []

            for col in range(self.table.columnCount()):
                item = self.table.item(row, col)
                product_data.append(item.text() if item else "")

            dialog = UpdateProductDialog(product_data, self)

            if dialog.exec_():
                self.load_data()

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    # ➕ Add Product
    def open_add_dialog(self):
        dialog = AddProductDialog(self)
        if dialog.exec_():
            self.load_data()

    # 🗑 Delete Product (FIXED FOR BATCH)
    def delete_selected(self):
        row = self.table.currentRow()

        if row == -1:
            QMessageBox.warning(self, "Warning", "Please select a product")
            return

        barcode = self.table.item(row, 2).text()
        batch = self.table.item(row, 3).text()  # ✅ IMPORTANT

        confirm = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Delete product with batch {batch}?"
        )

        if confirm == QMessageBox.Yes:
            try:
                InventoryService.remove_product(barcode, batch)
                self.load_data()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    # 💰 Billing Window
    def open_billing(self):
        try:
            self.billing_window = BillingWindow()
            self.billing_window.show()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    # 📊 Billing History
    def open_history(self):
        try:
            self.history_window = BillingHistoryWindow()
            self.history_window.show()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
    def open_alerts(self):
        self.alert_window = AlertsWindow()
        self.alert_window.show()
    def open_import_bill(self):

        dialog = ImportBillDialog(self)

        if dialog.exec_():
            self.load_data()