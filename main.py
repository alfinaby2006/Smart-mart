
import tkinter as tk
from tkinter import messagebox

from database.database import initialize_database
from modules.dashboard import Dashboard
from modules.products import Products
from modules.billing import Billing
from modules.sales import Sales
from modules.purchases import Purchases
from modules.purchase_history import PurchaseHistory


class SmartMartPOS:

    def __init__(self, root):

        self.root = root

        self.root.title("SmartMart POS")
        self.root.geometry("1200x750")
        self.root.minsize(1000, 650)

        self.root.configure(bg="#F4F6F9")

        self.create_sidebar()

        self.content = tk.Frame(
            self.root,
            bg="#F4F6F9"
        )

        self.content.pack(
            side="left",
            fill="both",
            expand=True
        )

        self.dashboard = Dashboard(self.content)
        self.products = Products(self.content)
        self.billing = Billing(self.content)
        self.sales = Sales(self.content)
        self.purchases = Purchases(self.content)
        self.purchase_history = PurchaseHistory(self.content)

        self.show_dashboard()

    def create_sidebar(self):

        self.sidebar = tk.Frame(
            self.root,
            bg="#172554",
            width=220
        )

        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(
            self.sidebar,
            text="SMARTMART",
            font=("Arial", 19, "bold"),
            bg="#172554",
            fg="white"
        ).pack(pady=(30, 5))

        tk.Label(
            self.sidebar,
            text="MINI MART MANAGEMENT",
            font=("Arial", 8),
            bg="#172554",
            fg="#94A3B8"
        ).pack(pady=(0, 30))

        menu_items = [
            "Dashboard",
            "Billing",
            "Products",
            "Purchase Entry",
            "Purchase History",
            "Sales",
            "Inventory",
            "Suppliers",
            "Customers",
            "Expenses",
            "Reports",
            "Settings"
        ]

        for item in menu_items:

            tk.Button(
                self.sidebar,
                text="   " + item,
                font=("Arial", 11),
                bg="#172554",
                fg="white",
                activebackground="#2563EB",
                activeforeground="white",
                relief="flat",
                bd=0,
                anchor="w",
                padx=15,
                cursor="hand2",
                command=lambda name=item: self.open_module(name)
            ).pack(fill="x", ipady=10)

    def show_dashboard(self):

        self.open_module("Dashboard")

    def open_module(self, name):

        self.dashboard.hide()
        self.products.hide()
        self.billing.hide()
        self.sales.hide()
        self.purchases.hide()
        self.purchase_history.hide()

        if name == "Dashboard":

            self.dashboard.show()

        elif name == "Products":

            self.products.show()

        elif name == "Billing":

            self.billing.show()

        elif name == "Sales":

            self.sales.show()

        elif name == "Purchase Entry":

            self.purchases.show()

        elif name == "Purchase History":

            self.purchase_history.show()

        else:

            messagebox.showinfo(
                "Coming Soon",
                name + " module will be developed soon!"
            )


if __name__ == "__main__":

    initialize_database()

    root = tk.Tk()

    app = SmartMartPOS(root)

    root.mainloop()
