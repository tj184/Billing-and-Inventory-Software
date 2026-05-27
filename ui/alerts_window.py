from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView
)

from services.inventory_service import InventoryService


class AlertsWindow(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("⚠ Low Stock Alerts")
        self.setGeometry(300, 300, 700, 400)

        layout = QVBoxLayout()

        title = QLabel("Products With Low Stock (Qty ≤ 1)")
        layout.addWidget(title)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(6)

        self.table.setHorizontalHeaderLabels([
            "Name",
            "Barcode",
            "Batch",
            "Expiry",
            "Quantity",
            "Selling Price"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        layout.addWidget(self.table)

        self.setLayout(layout)

        self.load_alerts()

    # ✅ Load low stock products
    def load_alerts(self):

        products = InventoryService.get_low_stock(threshold=1)

        self.table.setRowCount(len(products))

        for row_idx, p in enumerate(products):

            self.table.setItem(
                row_idx, 0,
                QTableWidgetItem(str(p[1]))
            )

            self.table.setItem(
                row_idx, 1,
                QTableWidgetItem(str(p[2]))
            )

            self.table.setItem(
                row_idx, 2,
                QTableWidgetItem(str(p[3]))
            )

            self.table.setItem(
                row_idx, 3,
                QTableWidgetItem(str(p[4]))
            )

            self.table.setItem(
                row_idx, 4,
                QTableWidgetItem(str(p[5]))
            )

            self.table.setItem(
                row_idx, 5,
                QTableWidgetItem(str(p[7]))
            )