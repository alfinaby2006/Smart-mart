
import tkinter as tk
from tkinter import ttk, messagebox
from contextlib import closing
from datetime import datetime, date, timedelta

from database.database import get_connection
from printing.receipt import generate_receipt, print_receipt


class Sales:

    def __init__(self, parent):

        self.parent = parent
        self.selected_sale_id = None

        self.frame = tk.Frame(parent, bg="#F4F6F9")

        self.create_interface()
        self.load_sales()

    def create_interface(self):

        tk.Label(
            self.frame,
            text="Sales History",
            font=("Arial", 24, "bold"),
            bg="#F4F6F9",
            fg="#172554"
        ).pack(anchor="w", padx=25, pady=(18, 3))

        tk.Label(
            self.frame,
            text="View previous bills, search sales and print old receipts.",
            font=("Arial", 10),
            bg="#F4F6F9",
            fg="#64748B"
        ).pack(anchor="w", padx=25)

        # Search and filters
        filter_frame = tk.LabelFrame(
            self.frame,
            text=" Search and Filters ",
            font=("Arial", 10, "bold"),
            bg="white",
            padx=12,
            pady=10
        )
        filter_frame.pack(fill="x", padx=25, pady=12)

        tk.Label(
            filter_frame,
            text="Search invoice / product / barcode:",
            bg="white",
            font=("Arial", 9)
        ).grid(row=0, column=0, sticky="w")

        self.search_entry = tk.Entry(
            filter_frame,
            font=("Arial", 10),
            width=28
        )
        self.search_entry.grid(
            row=1, column=0, padx=(0, 12), pady=4, sticky="ew"
        )
        self.search_entry.bind(
            "<Return>",
            lambda event: self.load_sales()
        )

        tk.Label(
            filter_frame,
            text="From Date:",
            bg="white",
            font=("Arial", 9)
        ).grid(row=0, column=1, sticky="w")

        self.from_date_entry = tk.Entry(
            filter_frame,
            font=("Arial", 10),
            width=13
        )
        self.from_date_entry.grid(
            row=1, column=1, padx=(0, 10), pady=4
        )

        tk.Label(
            filter_frame,
            text="To Date:",
            bg="white",
            font=("Arial", 9)
        ).grid(row=0, column=2, sticky="w")

        self.to_date_entry = tk.Entry(
            filter_frame,
            font=("Arial", 10),
            width=13
        )
        self.to_date_entry.grid(
            row=1, column=2, padx=(0, 10), pady=4
        )

        tk.Label(
            filter_frame,
            text="Payment:",
            bg="white",
            font=("Arial", 9)
        ).grid(row=0, column=3, sticky="w")

        self.payment_filter = tk.StringVar(value="All")

        self.payment_combo = ttk.Combobox(
            filter_frame,
            textvariable=self.payment_filter,
            values=["All", "Cash", "UPI", "Card"],
            state="readonly",
            width=10,
            font=("Arial", 9)
        )
        self.payment_combo.grid(
            row=1, column=3, padx=(0, 10), pady=4
        )

        tk.Button(
            filter_frame,
            text="Search",
            bg="#2563EB",
            fg="white",
            font=("Arial", 9, "bold"),
            relief="flat",
            padx=12,
            command=self.load_sales
        ).grid(row=1, column=4, padx=3)

        tk.Button(
            filter_frame,
            text="Today",
            bg="#E0F2FE",
            fg="#075985",
            font=("Arial", 9, "bold"),
            relief="flat",
            padx=10,
            command=self.filter_today
        ).grid(row=1, column=5, padx=3)

        tk.Button(
            filter_frame,
            text="This Month",
            bg="#E0F2FE",
            fg="#075985",
            font=("Arial", 9, "bold"),
            relief="flat",
            padx=10,
            command=self.filter_this_month
        ).grid(row=1, column=6, padx=3)

        tk.Button(
            filter_frame,
            text="Clear",
            bg="#F1F5F9",
            fg="#172554",
            font=("Arial", 9, "bold"),
            relief="flat",
            padx=10,
            command=self.clear_filters
        ).grid(row=1, column=7, padx=3)

        tk.Label(
            filter_frame,
            text="Date format: YYYY-MM-DD  (Example: 2026-12-22)",
            bg="white",
            fg="#64748B",
            font=("Arial", 8)
        ).grid(
            row=2, column=0, columnspan=5,
            sticky="w", pady=(5, 0)
        )

        filter_frame.columnconfigure(0, weight=1)

        # Sales summary
        summary_frame = tk.Frame(
            self.frame,
            bg="#F4F6F9"
        )
        summary_frame.pack(fill="x", padx=25, pady=(0, 10))

        self.sales_amount_label = self.create_summary_card(
            summary_frame, "TOTAL SALES", "₹0.00", 0
        )

        self.bill_count_label = self.create_summary_card(
            summary_frame, "TOTAL BILLS", "0", 1
        )

        self.discount_amount_label = self.create_summary_card(
            summary_frame, "TOTAL DISCOUNT", "₹0.00", 2
        )

        self.collected_amount_label = self.create_summary_card(
            summary_frame, "AMOUNT COLLECTED", "₹0.00", 3
        )

        # Sales records
        records_frame = tk.LabelFrame(
            self.frame,
            text=" Sales Records ",
            font=("Arial", 10, "bold"),
            bg="white",
            padx=8,
            pady=8
        )
        records_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(0, 8)
        )

        columns = (
            "invoice",
            "date",
            "subtotal",
            "discount",
            "total",
            "payment"
        )

        self.sales_table = ttk.Treeview(
            records_frame,
            columns=columns,
            show="headings",
            height=8,
            selectmode="browse"
        )

        headings = {
            "invoice": "Invoice Number",
            "date": "Date & Time",
            "subtotal": "Subtotal",
            "discount": "Discount",
            "total": "Grand Total",
            "payment": "Payment"
        }

        for column, heading in headings.items():
            self.sales_table.heading(column, text=heading)

        self.sales_table.column("invoice", width=125, anchor="center")
        self.sales_table.column("date", width=155, anchor="center")
        self.sales_table.column("subtotal", width=110, anchor="center")
        self.sales_table.column("discount", width=100, anchor="center")
        self.sales_table.column("total", width=120, anchor="center")
        self.sales_table.column("payment", width=90, anchor="center")

        sales_scrollbar = ttk.Scrollbar(
            records_frame,
            orient="vertical",
            command=self.sales_table.yview
        )

        self.sales_table.configure(
            yscrollcommand=sales_scrollbar.set
        )

        self.sales_table.pack(
            side="left",
            fill="both",
            expand=True
        )

        sales_scrollbar.pack(
            side="right",
            fill="y"
        )

        self.sales_table.bind(
            "<<TreeviewSelect>>",
            self.show_sale_details
        )

        # Product details
        details_frame = tk.LabelFrame(
            self.frame,
            text=" Selected Sale - Product Details ",
            font=("Arial", 10, "bold"),
            bg="white",
            padx=8,
            pady=7
        )

        details_frame.pack(
            fill="x",
            expand=False,
            padx=25,
            pady=(0, 8)
        )

        # Separate container for the table and scrollbar
        details_table_frame = tk.Frame(
            details_frame,
            bg="white"
        )

        details_table_frame.pack(
            fill="x",
            expand=True
        )

        detail_columns = (
            "product",
            "barcode",
            "quantity",
            "price",
            "amount"
        )

        self.details_table = ttk.Treeview(
            details_table_frame,
            columns=detail_columns,
            show="headings",
            height=6
        )

        detail_headings = {
            "product": "Product Name",
            "barcode": "Barcode",
            "quantity": "Quantity",
            "price": "Unit Price",
            "amount": "Amount"
        }

        for column, heading in detail_headings.items():
            self.details_table.heading(column, text=heading)

        self.details_table.column(
            "product",
            width=300,
            minwidth=180,
            stretch=True
        )

        self.details_table.column(
            "barcode",
            width=150,
            minwidth=100,
            stretch=True,
            anchor="center"
        )

        self.details_table.column(
            "quantity",
            width=120,
            minwidth=80,
            stretch=True,
            anchor="center"
        )

        self.details_table.column(
            "price",
            width=140,
            minwidth=100,
            stretch=True,
            anchor="center"
        )

        self.details_table.column(
            "amount",
            width=140,
            minwidth=100,
            stretch=True,
            anchor="center"
        )

        details_scrollbar = ttk.Scrollbar(
            details_table_frame,
            orient="vertical",
            command=self.details_table.yview
        )

        self.details_table.configure(
            yscrollcommand=details_scrollbar.set
        )

        # Grid layout ensures the table takes the available width
        details_table_frame.columnconfigure(0, weight=1)
        details_table_frame.rowconfigure(0, weight=1)

        self.details_table.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        details_scrollbar.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        self.sale_detail_label = tk.Label(
            details_frame,
            text="Select a sale above to view its products.",
            font=("Arial", 9),
            bg="white",
            fg="#64748B"
        )

        self.sale_detail_label.pack(
            anchor="w",
            fill="x",
            pady=(5, 0)
        )

        # Bottom buttons
        button_frame = tk.Frame(
            self.frame,
            bg="#F4F6F9"
        )

        button_frame.pack(
            fill="x",
            padx=25,
            pady=(0, 12)
        )

        tk.Button(
            button_frame,
            text="Refresh",
            font=("Arial", 9, "bold"),
            bg="white",
            fg="#172554",
            relief="solid",
            bd=1,
            padx=15,
            pady=6,
            command=self.load_sales
        ).pack(side="left")

        tk.Button(
            button_frame,
            text="Reprint Selected Receipt",
            font=("Arial", 9, "bold"),
            bg="#16A34A",
            fg="white",
            relief="flat",
            padx=15,
            pady=7,
            command=self.reprint_receipt
        ).pack(side="right")

    def create_summary_card(self, parent, heading, value, column):

        card = tk.Frame(
            parent,
            bg="white",
            padx=12,
            pady=8,
            relief="solid",
            bd=1
        )

        card.grid(
            row=0,
            column=column,
            sticky="ew",
            padx=(0, 8)
        )

        tk.Label(
            card,
            text=heading,
            font=("Arial", 8, "bold"),
            bg="white",
            fg="#64748B"
        ).pack(anchor="w")

        value_label = tk.Label(
            card,
            text=value,
            font=("Arial", 15, "bold"),
            bg="white",
            fg="#172554"
        )

        value_label.pack(anchor="w", pady=(3, 0))

        parent.columnconfigure(column, weight=1)

        return value_label

    @staticmethod
    def format_quantity(quantity):

        value = f"{float(quantity):.3f}".rstrip("0").rstrip(".")
        return value if value else "0"

    def get_date_filters(self):

        from_text = self.from_date_entry.get().strip()
        to_text = self.to_date_entry.get().strip()

        start_datetime = None
        end_datetime = None

        try:

            if from_text:
                start_date = datetime.strptime(
                    from_text, "%Y-%m-%d"
                ).date()

                start_datetime = start_date.strftime(
                    "%Y-%m-%d 00:00:00"
                )

            if to_text:
                end_date = datetime.strptime(
                    to_text, "%Y-%m-%d"
                ).date()

                end_datetime = (
                    end_date + timedelta(days=1)
                ).strftime("%Y-%m-%d 00:00:00")

            if from_text and to_text:
                if start_date > end_date:
                    raise ValueError(
                        "From Date cannot be later than To Date."
                    )

        except ValueError as error:

            messagebox.showwarning(
                "Invalid Date",
                "Please enter valid dates in YYYY-MM-DD format.\n\n"
                f"Details: {error}",
                parent=self.frame
            )

            return None

        return start_datetime, end_datetime

    def load_sales(self):

        date_filters = self.get_date_filters()

        if date_filters is None:
            return

        start_datetime, end_datetime = date_filters

        search_text = self.search_entry.get().strip()
        payment = self.payment_filter.get()

        query = """
            SELECT
                s.id,
                s.invoice_number,
                s.sale_datetime,
                s.subtotal,
                s.discount,
                s.grand_total,
                s.payment_method
            FROM sales s
            WHERE 1 = 1
        """

        parameters = []

        if start_datetime:
            query += " AND s.sale_datetime >= ?"
            parameters.append(start_datetime)

        if end_datetime:
            query += " AND s.sale_datetime < ?"
            parameters.append(end_datetime)

        if payment != "All":
            query += " AND s.payment_method = ?"
            parameters.append(payment)

        if search_text:

            query += """
                AND (
                    s.invoice_number LIKE ?
                    OR EXISTS (
                        SELECT 1
                        FROM sale_items si
                        WHERE si.sale_id = s.id
                          AND (
                              si.product_name LIKE ?
                              OR si.barcode LIKE ?
                          )
                    )
                )
            """

            search_pattern = f"%{search_text}%"

            parameters.extend([
                search_pattern,
                search_pattern,
                search_pattern
            ])

        query += " ORDER BY s.id DESC"

        try:

            with closing(get_connection()) as connection:

                sales = connection.execute(
                    query,
                    parameters
                ).fetchall()

            for item in self.sales_table.get_children():
                self.sales_table.delete(item)

            for item in self.details_table.get_children():
                self.details_table.delete(item)

            self.selected_sale_id = None

            total_sales = 0
            total_discount = 0
            total_bills = len(sales)

            for sale in sales:

                (
                    sale_id,
                    invoice,
                    sale_datetime,
                    subtotal,
                    discount,
                    grand_total,
                    payment_method
                ) = sale

                total_sales += float(grand_total or 0)
                total_discount += float(discount or 0)

                self.sales_table.insert(
                    "",
                    "end",
                    iid=str(sale_id),
                    values=(
                        invoice,
                        sale_datetime,
                        f"₹{float(subtotal):.2f}",
                        f"₹{float(discount):.2f}",
                        f"₹{float(grand_total):.2f}",
                        payment_method
                    )
                )

            self.sales_amount_label.config(
                text=f"₹{total_sales:.2f}"
            )

            self.bill_count_label.config(
                text=str(total_bills)
            )

            self.discount_amount_label.config(
                text=f"₹{total_discount:.2f}"
            )

            self.collected_amount_label.config(
                text=f"₹{total_sales:.2f}"
            )

            if total_bills == 0:
                self.sale_detail_label.config(
                    text="No sales found for the selected filters."
                )
            else:
                self.sale_detail_label.config(
                    text=(
                        f"{total_bills} sale record(s) found. "
                        "Select one to view its products."
                    )
                )

        except Exception as error:

            messagebox.showerror(
                "Sales History Error",
                str(error),
                parent=self.frame
            )

    def show_sale_details(self, event=None):

        selected = self.sales_table.selection()

        if not selected:
            return

        sale_id = int(selected[0])
        self.selected_sale_id = sale_id

        for item in self.details_table.get_children():
            self.details_table.delete(item)

        try:

            with closing(get_connection()) as connection:

                sale = connection.execute(
                    """
                    SELECT
                        invoice_number,
                        sale_datetime,
                        subtotal,
                        discount,
                        grand_total,
                        payment_method
                    FROM sales
                    WHERE id = ?
                    """,
                    (sale_id,)
                ).fetchone()

                items = connection.execute(
                    """
                    SELECT
                        product_name,
                        barcode,
                        quantity,
                        unit_price,
                        line_total
                    FROM sale_items
                    WHERE sale_id = ?
                    ORDER BY id
                    """,
                    (sale_id,)
                ).fetchall()

            if not sale:

                messagebox.showwarning(
                    "Sale Not Found",
                    "The selected sale could not be found.",
                    parent=self.frame
                )
                return

            for product in items:

                name, barcode, quantity, price, total = product

                self.details_table.insert(
                    "",
                    "end",
                    values=(
                        name,
                        barcode or "",
                        self.format_quantity(quantity),
                        f"₹{float(price):.2f}",
                        f"₹{float(total):.2f}"
                    )
                )

            invoice, sale_datetime, subtotal, discount, grand_total, payment = sale

            self.sale_detail_label.config(
                text=(
                    f"Invoice: {invoice}    |    "
                    f"Subtotal: ₹{float(subtotal):.2f}    |    "
                    f"Discount: ₹{float(discount):.2f}    |    "
                    f"Grand Total: ₹{float(grand_total):.2f}    |    "
                    f"Payment: {payment}"
                ),
                fg="#172554"
            )

        except Exception as error:

            messagebox.showerror(
                "Sale Details Error",
                str(error),
                parent=self.frame
            )

    def filter_today(self):

        today = date.today().strftime("%Y-%m-%d")

        self.from_date_entry.delete(0, tk.END)
        self.from_date_entry.insert(0, today)

        self.to_date_entry.delete(0, tk.END)
        self.to_date_entry.insert(0, today)

        self.load_sales()

    def filter_this_month(self):

        today = date.today()
        first_day = today.replace(day=1)

        self.from_date_entry.delete(0, tk.END)
        self.from_date_entry.insert(
            0, first_day.strftime("%Y-%m-%d")
        )

        self.to_date_entry.delete(0, tk.END)
        self.to_date_entry.insert(
            0, today.strftime("%Y-%m-%d")
        )

        self.load_sales()

    def clear_filters(self):

        self.search_entry.delete(0, tk.END)

        self.from_date_entry.delete(0, tk.END)
        self.to_date_entry.delete(0, tk.END)

        self.payment_filter.set("All")

        self.load_sales()

    def reprint_receipt(self):

        if self.selected_sale_id is None:

            messagebox.showwarning(
                "No Sale Selected",
                "Please select a sale from the Sales Records table first.",
                parent=self.frame
            )
            return

        selected = self.sales_table.selection()

        if not selected:
            return

        invoice = self.sales_table.item(
            selected[0], "values"
        )[0]

        confirm = messagebox.askyesno(
            "Reprint Receipt",
            f"Do you want to regenerate and print receipt {invoice}?",
            parent=self.frame
        )

        if not confirm:
            return

        try:

            pdf_path = generate_receipt(self.selected_sale_id)
            print_receipt(pdf_path)

            messagebox.showinfo(
                "Receipt",
                f"Receipt {invoice} sent to the printer.",
                parent=self.frame
            )

        except Exception as error:

            messagebox.showerror(
                "Printing Error",
                "Could not print the selected receipt.\n\n"
                f"Details: {error}",
                parent=self.frame
            )

    def show(self):

        self.frame.pack(fill="both", expand=True)
        self.load_sales()

    def hide(self):

        self.frame.pack_forget()
