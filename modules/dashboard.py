
import tkinter as tk
from tkinter import ttk
from contextlib import closing
from datetime import date

from database.database import get_connection


class Dashboard:

    def __init__(self, parent):

        self.parent = parent

        self.frame = tk.Frame(
            parent,
            bg="#F4F6F9"
        )

        self.create_dashboard()

    def create_dashboard(self):

        # Dashboard heading
        tk.Label(
            self.frame,
            text="Dashboard",
            font=("Arial", 25, "bold"),
            bg="#F4F6F9",
            fg="#172554"
        ).pack(anchor="w", padx=30, pady=(30, 5))

        tk.Label(
            self.frame,
            text="Welcome to SmartMart POS!",
            font=("Arial", 11),
            bg="#F4F6F9",
            fg="#64748B"
        ).pack(anchor="w", padx=30)

        # Summary cards
        cards_frame = tk.Frame(
            self.frame,
            bg="#F4F6F9"
        )

        cards_frame.pack(
            fill="x",
            padx=20,
            pady=30
        )

        cards = [
            ("Today's Sales", "₹ 0.00", "#2563EB"),
            ("Total Products", "0", "#0891B2"),
            ("Low Stock Items", "0", "#D97706"),
            ("Today's Purchases", "₹ 0.00", "#16A34A")
        ]

        for index, (title, value, color) in enumerate(cards):

            card = tk.Frame(
                cards_frame,
                bg="white",
                highlightbackground="#E2E8F0",
                highlightthickness=1
            )

            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=8,
                ipady=18
            )

            tk.Label(
                card,
                text=title,
                font=("Arial", 10),
                bg="white",
                fg="#64748B"
            ).pack(anchor="w", padx=15, pady=(10, 5))

            value_label = tk.Label(
                card,
                text=value,
                font=("Arial", 21, "bold"),
                bg="white",
                fg=color
            )

            value_label.pack(
                anchor="w",
                padx=15,
                pady=(0, 10)
            )

            # Keep a reference to Today's Sales value
            if index == 0:
                self.today_sales_label = value_label

        # Recent transactions section
        tk.Label(
            self.frame,
            text="Recent Transactions",
            font=("Arial", 17, "bold"),
            bg="#F4F6F9",
            fg="#172554"
        ).pack(anchor="w", padx=30, pady=(10, 12))

        table_frame = tk.Frame(
            self.frame,
            bg="white"
        )

        table_frame.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(0, 25)
        )

        columns = (
            "invoice",
            "date",
            "amount",
            "payment"
        )

        self.recent_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=8
        )

        self.recent_table.heading(
            "invoice",
            text="Invoice No."
        )

        self.recent_table.heading(
            "date",
            text="Date"
        )

        self.recent_table.heading(
            "amount",
            text="Amount"
        )

        self.recent_table.heading(
            "payment",
            text="Payment Method"
        )

        self.recent_table.column(
            "invoice",
            width=150,
            anchor="center"
        )

        self.recent_table.column(
            "date",
            width=180,
            anchor="center"
        )

        self.recent_table.column(
            "amount",
            width=150,
            anchor="center"
        )

        self.recent_table.column(
            "payment",
            width=180,
            anchor="center"
        )

        self.recent_table.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        # Message shown when there are no transactions
        self.empty_label = tk.Label(
            table_frame,
            text="No transactions yet",
            font=("Arial", 10),
            bg="white",
            fg="#94A3B8"
        )

        self.empty_label.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

    def load_dashboard_data(self):

        try:

            today = date.today().strftime("%Y-%m-%d")

            with closing(get_connection()) as connection:

                # Today's sales
                today_sales = connection.execute(
                    """
                    SELECT COALESCE(SUM(grand_total), 0)
                    FROM sales
                    WHERE sale_datetime LIKE ?
                    """,
                    (today + "%",)
                ).fetchone()[0]

                # Recent transactions
                recent_sales = connection.execute(
                    """
                    SELECT
                        invoice_number,
                        sale_datetime,
                        grand_total,
                        payment_method
                    FROM sales
                    ORDER BY id DESC
                    LIMIT 8
                    """
                ).fetchall()

            # Update Today's Sales card
            self.today_sales_label.config(
                text=f"₹ {float(today_sales or 0):.2f}"
            )

            # Clear previous transaction records
            for item in self.recent_table.get_children():
                self.recent_table.delete(item)

            # Display recent transactions
            for sale in recent_sales:

                invoice, sale_datetime, amount, payment = sale

                self.recent_table.insert(
                    "",
                    "end",
                    values=(
                        invoice,
                        sale_datetime,
                        f"₹ {float(amount or 0):.2f}",
                        payment
                    )
                )

            # Show or hide empty message
            if recent_sales:
                self.empty_label.place_forget()
            else:
                self.empty_label.place(
                    relx=0.5,
                    rely=0.5,
                    anchor="center"
                )

        except Exception as error:

            print("Dashboard loading error:", error)

    def show(self):

        self.frame.pack(fill="both", expand=True)

        # Refresh data whenever Dashboard opens
        self.load_dashboard_data()

    def hide(self):

        self.frame.pack_forget()
