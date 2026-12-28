
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from contextlib import closing
from datetime import datetime, date

from database.database import get_connection


class PurchaseHistory:

    def __init__(self, parent):

        self.parent = parent
        self.selected_purchase_id = None
        self.search_placeholder = "Search purchase no. / supplier / invoice..."

        self.frame = tk.Frame(parent, bg="#F4F6F9")

        self.create_screen()
        self.load_history()

    # =====================================
    # CREATE SCREEN
    # =====================================

    def create_screen(self):

        tk.Label(
            self.frame,
            text="Purchase History",
            font=("Arial", 25, "bold"),
            bg="#F4F6F9",
            fg="#172554"
        ).pack(anchor="w", padx=30, pady=(25, 5))

        tk.Label(
            self.frame,
            text="View and track all supplier purchases",
            font=("Arial", 10),
            bg="#F4F6F9",
            fg="#64748B"
        ).pack(anchor="w", padx=30)

        # =====================================
        # SUMMARY CARDS
        # =====================================

        summary_frame = tk.Frame(self.frame, bg="#F4F6F9")

        summary_frame.pack(fill="x", padx=30, pady=18)

        self.total_amount_label = self.create_summary_card(
            summary_frame, "Total Purchase Amount", "₹0.00", 0
        )

        self.bill_count_label = self.create_summary_card(
            summary_frame, "Total Purchase Bills", "0", 1
        )

        self.average_label = self.create_summary_card(
            summary_frame, "Average Bill Amount", "₹0.00", 2
        )

        # =====================================
        # SEARCH AND FILTERS
        # =====================================

        filter_frame = tk.LabelFrame(
            self.frame,
            text="  Search and Filters  ",
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#172554",
            padx=15,
            pady=12
        )

        filter_frame.pack(
            fill="x",
            padx=30,
            pady=(0, 12)
        )

        # Search row

        tk.Label(
            filter_frame,
            text="Search Purchases",
            font=("Arial", 9, "bold"),
            bg="white",
            fg="#334155"
        ).grid(
            row=0, column=0,
            sticky="w",
            padx=5, pady=(0, 4)
        )

        self.search_entry = ttk.Entry(
            filter_frame,
            width=40
        )

        self.search_entry.grid(
            row=1, column=0,
            sticky="ew",
            padx=5, pady=(0, 10)
        )

        self.search_entry.insert(0, self.search_placeholder)
        self.search_entry.config(foreground="#94A3B8")

        self.search_entry.bind(
            "<FocusIn>",
            self.clear_search_placeholder
        )

        self.search_entry.bind(
            "<FocusOut>",
            self.restore_search_placeholder
        )

        self.search_entry.bind(
            "<Return>",
            lambda event: self.load_history()
        )

        # Date filters

        date_frame = tk.Frame(
            filter_frame,
            bg="white"
        )

        date_frame.grid(
            row=0, column=1,
            rowspan=2,
            sticky="nsew",
            padx=(15, 5)
        )

        tk.Label(
            date_frame,
            text="Filter by Date",
            font=("Arial", 9, "bold"),
            bg="white",
            fg="#334155"
        ).grid(
            row=0, column=0,
            columnspan=2,
            sticky="w",
            pady=(0, 4)
        )

        tk.Label(
            date_frame,
            text="From Date",
            font=("Arial", 8),
            bg="white",
            fg="#64748B"
        ).grid(row=1, column=0, sticky="w")

        tk.Label(
            date_frame,
            text="To Date",
            font=("Arial", 8),
            bg="white",
            fg="#64748B"
        ).grid(row=1, column=1, sticky="w", padx=(8, 0))

        self.from_date = ttk.Entry(
            date_frame,
            width=14
        )

        self.from_date.grid(
            row=2, column=0,
            sticky="w",
            pady=3
        )

        self.to_date = ttk.Entry(
            date_frame,
            width=14
        )

        self.to_date.grid(
            row=2, column=1,
            sticky="w",
            padx=(8, 0),
            pady=3
        )

        # Quick date shortcuts

        shortcut_frame = tk.Frame(
            date_frame,
            bg="white"
        )

        shortcut_frame.grid(
            row=3, column=0,
            columnspan=2,
            sticky="w",
            pady=(5, 0)
        )

        self.create_button(
            shortcut_frame,
            "Today",
            self.filter_today,
            "#E0F2FE",
            "#0369A1"
        ).pack(side="left", padx=(0, 6))

        self.create_button(
            shortcut_frame,
            "This Month",
            self.filter_this_month,
            "#E0F2FE",
            "#0369A1"
        ).pack(side="left")

        # Action buttons

        action_frame = tk.Frame(
            filter_frame,
            bg="white"
        )

        action_frame.grid(
            row=0, column=2,
            rowspan=2,
            sticky="e",
            padx=(15, 0)
        )

        self.create_button(
            action_frame,
            "Search",
            self.load_history,
            "#2563EB",
            "white"
        ).pack(fill="x", pady=(0, 6))

        self.create_button(
            action_frame,
            "Clear Filters",
            self.clear_filters,
            "#64748B",
            "white"
        ).pack(fill="x", pady=3)

        self.create_button(
            action_frame,
            "Refresh",
            self.load_history,
            "#16A34A",
            "white"
        ).pack(fill="x", pady=(6, 0))

        filter_frame.grid_columnconfigure(0, weight=2)
        filter_frame.grid_columnconfigure(1, weight=2)
        filter_frame.grid_columnconfigure(2, weight=0)

        # =====================================
        # PURCHASE RECORDS
        # =====================================

        records_frame = tk.LabelFrame(
            self.frame,
            text="Purchase Records",
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#172554",
            padx=8,
            pady=8
        )

        records_frame.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(0, 10)
        )

        records_container = tk.Frame(records_frame, bg="white")
        records_container.pack(fill="both", expand=True)

        columns = (
            "purchase_number",
            "supplier",
            "supplier_invoice",
            "date",
            "subtotal",
            "discount",
            "total"
        )

        self.records_table = ttk.Treeview(
            records_container,
            columns=columns,
            show="headings",
            height=7
        )

        headings = {
            "purchase_number": "Purchase Number",
            "supplier": "Supplier",
            "supplier_invoice": "Supplier Invoice",
            "date": "Purchase Date",
            "subtotal": "Subtotal",
            "discount": "Discount",
            "total": "Grand Total"
        }

        widths = {
            "purchase_number": 120,
            "supplier": 150,
            "supplier_invoice": 130,
            "date": 145,
            "subtotal": 110,
            "discount": 90,
            "total": 120
        }

        for column in columns:

            self.records_table.heading(
                column,
                text=headings[column]
            )

            self.records_table.column(
                column,
                width=widths[column],
                anchor="center",
                stretch=True
            )

        records_scrollbar = ttk.Scrollbar(
            records_container,
            orient="vertical",
            command=self.records_table.yview
        )

        self.records_table.configure(
            yscrollcommand=records_scrollbar.set
        )

        self.records_table.pack(
            side="left",
            fill="both",
            expand=True
        )

        records_scrollbar.pack(side="right", fill="y")

        self.records_table.bind(
            "<<TreeviewSelect>>",
            self.show_purchase_details
        )

        # =====================================
        # PURCHASE DETAILS
        # =====================================

        details_frame = tk.LabelFrame(
            self.frame,
            text="Selected Purchase Details",
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#172554",
            padx=8,
            pady=8
        )

        details_frame.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(0, 20)
        )

        details_container = tk.Frame(details_frame, bg="white")
        details_container.pack(fill="both", expand=True)

        detail_columns = (
            "product",
            "quantity",
            "purchase_price",
            "selling_price",
            "total"
        )

        self.details_table = ttk.Treeview(
            details_container,
            columns=detail_columns,
            show="headings",
            height=5
        )

        detail_headings = {
            "product": "Product Name",
            "quantity": "Quantity",
            "purchase_price": "Purchase Price",
            "selling_price": "Selling Price",
            "total": "Line Total"
        }

        for column in detail_columns:

            self.details_table.heading(
                column,
                text=detail_headings[column]
            )

            self.details_table.column(
                column,
                width=150,
                anchor="center",
                stretch=True
            )

        details_scrollbar = ttk.Scrollbar(
            details_container,
            orient="vertical",
            command=self.details_table.yview
        )

        self.details_table.configure(
            yscrollcommand=details_scrollbar.set
        )

        self.details_table.pack(
            side="left",
            fill="both",
            expand=True
        )

        details_scrollbar.pack(side="right", fill="y")

        self.details_total_label = tk.Label(
            details_frame,
            text="Select a purchase to view its products.",
            font=("Arial", 10, "bold"),
            bg="white",
            fg="#16A34A",
            anchor="e"
        )

        self.details_total_label.pack(fill="x", pady=(8, 2))

    # =====================================
    # BUTTON HELPER
    # =====================================

    def create_button(
        self,
        parent,
        text,
        command,
        bg,
        fg
    ):

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground=bg,
            activeforeground=fg,
            relief="flat",
            font=("Arial", 9, "bold"),
            padx=12,
            pady=6,
            cursor="hand2"
        )

    # =====================================
    # SEARCH PLACEHOLDER
    # =====================================

    def clear_search_placeholder(self, event=None):

        if self.search_entry.get() == self.search_placeholder:

            self.search_entry.delete(0, tk.END)
            self.search_entry.config(foreground="#172554")

    def restore_search_placeholder(self, event=None):

        if not self.search_entry.get().strip():

            self.search_entry.delete(0, tk.END)
            self.search_entry.insert(0, self.search_placeholder)
            self.search_entry.config(foreground="#94A3B8")

    def get_search_value(self):

        value = self.search_entry.get().strip()

        if value == self.search_placeholder:
            return ""

        return value

    # =====================================
    # DATE SHORTCUTS
    # =====================================

    def filter_today(self):

        today = date.today().strftime("%Y-%m-%d")

        self.from_date.delete(0, tk.END)
        self.from_date.insert(0, today)

        self.to_date.delete(0, tk.END)
        self.to_date.insert(0, today)

        self.load_history()

    def filter_this_month(self):

        today = date.today()

        first_day = today.replace(day=1).strftime("%Y-%m-%d")
        last_day = today.strftime("%Y-%m-%d")

        self.from_date.delete(0, tk.END)
        self.from_date.insert(0, first_day)

        self.to_date.delete(0, tk.END)
        self.to_date.insert(0, last_day)

        self.load_history()

    # =====================================
    # SUMMARY CARD
    # =====================================

    def create_summary_card(
        self,
        parent,
        title,
        value,
        column
    ):

        card = tk.Frame(
            parent,
            bg="white",
            padx=18,
            pady=12,
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )

        card.grid(
            row=0,
            column=column,
            padx=6,
            sticky="nsew"
        )

        parent.grid_columnconfigure(column, weight=1)

        tk.Label(
            card,
            text=title,
            font=("Arial", 9),
            bg="white",
            fg="#64748B"
        ).pack(anchor="w")

        value_label = tk.Label(
            card,
            text=value,
            font=("Arial", 18, "bold"),
            bg="white",
            fg="#172554"
        )

        value_label.pack(anchor="w", pady=(5, 0))

        return value_label

    # =====================================
    # CLEAR TABLES
    # =====================================

    def clear_records(self):

        for row in self.records_table.get_children():
            self.records_table.delete(row)

        for row in self.details_table.get_children():
            self.details_table.delete(row)

        self.selected_purchase_id = None

        self.details_total_label.config(
            text="Select a purchase to view its products."
        )

    # =====================================
    # LOAD PURCHASE HISTORY
    # =====================================

    def load_history(self):

        search = self.get_search_value()

        from_date = self.from_date.get().strip()
        to_date = self.to_date.get().strip()

        if from_date:
            try:
                datetime.strptime(from_date, "%Y-%m-%d")
            except ValueError:
                messagebox.showwarning(
                    "Invalid From Date",
                    "Use YYYY-MM-DD format."
                )
                return

        if to_date:
            try:
                datetime.strptime(to_date, "%Y-%m-%d")
            except ValueError:
                messagebox.showwarning(
                    "Invalid To Date",
                    "Use YYYY-MM-DD format."
                )
                return

        if from_date and to_date and from_date > to_date:
            messagebox.showwarning(
                "Invalid Date Range",
                "From Date cannot be after To Date."
            )
            return

        conditions = []
        parameters = []

        if search:

            conditions.append("""
                (
                    purchase_number LIKE ?
                    OR supplier_name LIKE ?
                    OR supplier_invoice_number LIKE ?
                )
            """)

            value = f"%{search}%"

            parameters.extend([value, value, value])

        if from_date:

            conditions.append(
                "date(purchase_datetime) >= date(?)"
            )

            parameters.append(from_date)

        if to_date:

            conditions.append(
                "date(purchase_datetime) <= date(?)"
            )

            parameters.append(to_date)

        where_clause = ""

        if conditions:
            where_clause = "WHERE " + " AND ".join(conditions)

        query = f"""
            SELECT
                id,
                purchase_number,
                supplier_name,
                supplier_invoice_number,
                purchase_datetime,
                subtotal,
                discount,
                grand_total
            FROM purchases
            {where_clause}
            ORDER BY id DESC
        """

        try:

            with closing(get_connection()) as connection:

                records = connection.execute(
                    query,
                    parameters
                ).fetchall()

                summary = connection.execute(
                    f"""
                    SELECT
                        COUNT(*),
                        COALESCE(SUM(grand_total), 0),
                        COALESCE(AVG(grand_total), 0)
                    FROM purchases
                    {where_clause}
                    """,
                    parameters
                ).fetchone()

            self.clear_records()

            for record in records:

                (
                    purchase_id,
                    purchase_number,
                    supplier,
                    supplier_invoice,
                    purchase_datetime,
                    subtotal,
                    discount,
                    grand_total
                ) = record

                self.records_table.insert(
                    "",
                    "end",
                    iid=str(purchase_id),
                    values=(
                        purchase_number,
                        supplier,
                        supplier_invoice or "-",
                        purchase_datetime,
                        f"₹{subtotal:.2f}",
                        f"₹{discount:.2f}",
                        f"₹{grand_total:.2f}"
                    )
                )

            bill_count, total_amount, average_amount = summary

            self.total_amount_label.config(
                text=f"₹{total_amount:.2f}"
            )

            self.bill_count_label.config(
                text=str(bill_count)
            )

            self.average_label.config(
                text=f"₹{average_amount:.2f}"
            )

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

    # =====================================
    # SHOW PURCHASE DETAILS
    # =====================================

    def show_purchase_details(self, event=None):

        selected = self.records_table.selection()

        if not selected:
            return

        purchase_id = int(selected[0])

        try:

            with closing(get_connection()) as connection:

                purchase = connection.execute("""
                    SELECT
                        purchase_number,
                        supplier_name,
                        supplier_invoice_number,
                        purchase_datetime,
                        subtotal,
                        discount,
                        grand_total
                    FROM purchases
                    WHERE id = ?
                """, (purchase_id,)).fetchone()

                items = connection.execute("""
                    SELECT
                        product_name,
                        quantity,
                        purchase_price,
                        selling_price,
                        line_total
                    FROM purchase_items
                    WHERE purchase_id = ?
                    ORDER BY id
                """, (purchase_id,)).fetchall()

            for row in self.details_table.get_children():
                self.details_table.delete(row)

            if not purchase:
                return

            self.selected_purchase_id = purchase_id

            for item in items:

                (
                    product_name,
                    quantity,
                    purchase_price,
                    selling_price,
                    line_total
                ) = item

                self.details_table.insert(
                    "",
                    "end",
                    values=(
                        product_name,
                        f"{quantity:g}",
                        f"₹{purchase_price:.2f}",
                        f"₹{selling_price:.2f}",
                        f"₹{line_total:.2f}"
                    )
                )

            (
                purchase_number,
                supplier,
                supplier_invoice,
                purchase_datetime,
                subtotal,
                discount,
                grand_total
            ) = purchase

            self.details_total_label.config(
                text=(
                    f"{purchase_number}  |  "
                    f"Supplier: {supplier}  |  "
                    f"Subtotal: ₹{subtotal:.2f}  |  "
                    f"Discount: ₹{discount:.2f}  |  "
                    f"Grand Total: ₹{grand_total:.2f}"
                )
            )

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

    # =====================================
    # CLEAR FILTERS
    # =====================================

    def clear_filters(self):

        self.search_entry.delete(0, tk.END)

        self.from_date.delete(0, tk.END)
        self.to_date.delete(0, tk.END)

        self.restore_search_placeholder()

        self.load_history()

    # =====================================
    # SHOW AND HIDE
    # =====================================

    def show(self):

        self.frame.pack(
            fill="both",
            expand=True
        )

        self.load_history()

    def hide(self):

        self.frame.pack_forget()
