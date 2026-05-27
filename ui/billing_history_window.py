from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLineEdit, QTableWidget, QTableWidgetItem,
    QLabel, QHeaderView, QMessageBox, QDateEdit
)
from PyQt5.QtCore import QDate

import os
import sys
import subprocess

from services.billing_service import BillingService
from database import connect


# 🔓 Open PDF file (cross-platform)
def open_file(path):
    try:
        if sys.platform == "win32":
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.call(["open", path])
        else:
            subprocess.call(["xdg-open", path])
    except Exception as e:
        print("Error opening file:", e)


class BillingHistoryWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Billing History")
        self.setGeometry(200, 200, 950, 520)

        layout = QVBoxLayout()

        # 🔍 Filters
        filter_layout = QHBoxLayout()

        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("Search by Mobile Number")

        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())

        self.search_btn = QPushButton("🔍 Search")
        self.reset_btn = QPushButton("♻ Reset")
        self.print_btn = QPushButton("🖨 Print Selected")  # ✅ NEW

        filter_layout.addWidget(self.phone_input)
        filter_layout.addWidget(self.date_input)
        filter_layout.addWidget(self.search_btn)
        filter_layout.addWidget(self.reset_btn)
        filter_layout.addWidget(self.print_btn)

        layout.addLayout(filter_layout)

        # 📊 Table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            "Bill ID", "Customer Name", "Phone", "Total", "Date"
        ])

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(self.table.SelectRows)

        layout.addWidget(self.table)
        self.setLayout(layout)

        # 🔗 Events
        self.search_btn.clicked.connect(self.search_bills)
        self.reset_btn.clicked.connect(self.load_all)
        self.print_btn.clicked.connect(self.print_selected)

        # ✅ Double click to open invoice
        self.table.cellDoubleClicked.connect(self.open_invoice)

        self.load_all()

    # 📥 Load all bills
    def load_all(self):
        try:
            bills = BillingService.get_bills_by_filters()
            self.populate_table(bills)
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    # 🔍 Search
    def search_bills(self):
        try:
            phone = self.phone_input.text().strip()
            date = self.date_input.date().toString("yyyy-MM-dd")

            bills = BillingService.get_bills_by_filters(phone, date)
            self.populate_table(bills)

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    # 📊 Populate table
    def populate_table(self, bills):
        self.table.setRowCount(len(bills))

        for row_idx, row in enumerate(bills):
            for col_idx, value in enumerate(row):
                self.table.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))

    # 📂 Open invoice (double click)
    def open_invoice(self, row, column):
        try:
            bill_id = self.table.item(row, 0).text()

            conn = connect()
            cursor = conn.cursor()

            cursor.execute("SELECT pdf_path FROM bills WHERE id=?", (bill_id,))
            result = cursor.fetchone()

            conn.close()

            if result and result[0]:
                if os.path.exists(result[0]):
                    open_file(result[0])
                else:
                    QMessageBox.warning(self, "Error", "PDF file not found")
            else:
                QMessageBox.warning(self, "Error", "Invoice not found")

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    # 🖨 Print/Open selected invoice
    def print_selected(self):
        row = self.table.currentRow()

        if row == -1:
            QMessageBox.warning(self, "Warning", "Select a bill first")
            return

        try:
            bill_id = self.table.item(row, 0).text()

            conn = connect()
            cursor = conn.cursor()

            cursor.execute("SELECT pdf_path FROM bills WHERE id=?", (bill_id,))
            result = cursor.fetchone()

            conn.close()

            if result and result[0]:
                if os.path.exists(result[0]):
                    open_file(result[0])  # opens PDF → user can print
                else:
                    QMessageBox.warning(self, "Error", "PDF file not found")
            else:
                QMessageBox.warning(self, "Error", "Invoice not found")

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))