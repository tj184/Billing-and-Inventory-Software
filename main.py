from database import create_table
import sys
from PyQt5.QtWidgets import QApplication
from ui.alerts_window import AlertsWindow

from ui.main_window import MainWindow
from inventory import (
    add_product,
    view_products,
    update_product,
    delete_product
)


def menu():
    while True:
        print("\n===== Medical Store Inventory =====")
        print("1. Add Product")
        print("2. View Products")
        print("3. Update Product")
        print("4. Delete Product")
        print("5. Exit")

        choice = input("Enter choice: ")

        # ✅ ADD PRODUCT
        if choice == "1":
            name = input("Name: ")
            barcode = input("Scan/Enter Barcode: ")
            batch = input("Batch No: ")
            expiry = input("Expiry (YYYY-MM-DD): ")
            quantity = int(input("Quantity: "))
            mrp = float(input("MRP: "))
            selling_price = float(input("Selling Price: "))

            add_product(
                name,
                barcode,
                batch,
                expiry,
                quantity,
                mrp,
                selling_price
            )

        # ✅ VIEW PRODUCTS
        elif choice == "2":
            products = view_products()

            for p in products:
                print(p)

        # ✅ UPDATE PRODUCT
        elif choice == "3":
            barcode = input("Enter Barcode: ")
            batch = input("Enter Batch: ")

            quantity = input("New Quantity (leave blank to skip): ")
            price = input("New Price (leave blank to skip): ")

            quantity = int(quantity) if quantity else None
            price = float(price) if price else None

            update_product(
                barcode,
                batch,
                quantity,
                price
            )

            print("✅ Product updated!")

        # ✅ DELETE PRODUCT
        elif choice == "4":
            barcode = input("Enter Barcode: ")
            batch = input("Enter Batch: ")

            delete_product(barcode, batch)

            print("✅ Product deleted!")

        # ✅ EXIT
        elif choice == "5":
            break

        else:
            print("❌ Invalid choice!")


if __name__ == "__main__":

    # Create DB tables
    create_table()

    # Start PyQt App
    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec_())