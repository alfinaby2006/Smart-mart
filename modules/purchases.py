
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import math
from contextlib import closing
from datetime import datetime

from database.database import get_connection


class Purchases:

    def __init__(self, parent):

        self.parent = parent

        self.frame = tk.Frame(
            parent,
            bg="#F4F6F9"
        )

        self.items = []
        self.product_map = {}
        self.all_product_names = []
        self.search_results = []
        self.editing_index = None

        self.create_screen()
        self.load_products()

    def create_screen(self):

        # =====================================
        # HEADING
        # =====================================

        tk.Label(
            self.frame,
            text="Purchase Entry",
            font=("Arial", 25, "bold"),
            bg="#F4F6F9",
            fg="#172554"
        ).pack(anchor="w", padx=30, pady=(25, 5))

        tk.Label(
            self.frame,
            text="Record products purchased from suppliers",
            font=("Arial", 10),
            bg="#F4F6F9",
            fg="#64748B"
        ).pack(anchor="w", padx=30)

        # =====================================
        # SUPPLIER DETAILS
        # =====================================

        details_frame = tk.LabelFrame(
            self.frame,
            text="Supplier Details",
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#172554",
            padx=15,
            pady=12
        )

        details_frame.pack(
            fill="x",
            padx=30,
            pady=18
        )

        tk.Label(
            details_frame,
            text="Supplier Name",
            bg="white"
        ).grid(row=0, column=0, sticky="w", padx=5, pady=5)

        self.supplier_entry = ttk.Entry(
            details_frame,
            width=30
        )

        self.supplier_entry.grid(
            row=1, column=0,
            sticky="ew",
            padx=5, pady=5
        )

        tk.Label(
            details_frame,
            text="Supplier Invoice Number",
            bg="white"
        ).grid(row=0, column=1, sticky="w", padx=5, pady=5)

        self.invoice_entry = ttk.Entry(
            details_frame,
            width=25
        )

        self.invoice_entry.grid(
            row=1, column=1,
            sticky="ew",
            padx=5, pady=5
        )

        tk.Label(
            details_frame,
            text="Purchase Date (YYYY-MM-DD)",
            bg="white"
        ).grid(row=0, column=2, sticky="w", padx=5, pady=5)

        self.date_entry = ttk.Entry(
            details_frame,
            width=20
        )

        self.date_entry.grid(
            row=1, column=2,
            sticky="ew",
            padx=5, pady=5
        )

        self.date_entry.insert(
            0,
            datetime.now().strftime("%Y-%m-%d")
        )

        # =====================================
        # PRODUCT ENTRY
        # =====================================

        product_frame = tk.LabelFrame(
            self.frame,
            text="Add Purchase Products",
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#172554",
            padx=12,
            pady=12
        )

        product_frame.pack(
            fill="x",
            padx=30,
            pady=(0, 12)
        )

        tk.Label(
            product_frame,
            text="Product",
            bg="white"
        ).grid(row=0, column=0, sticky="w", padx=5)

        # Use the same Entry + Listbox search mechanism as the Billing screen.
        # The suggestion list never takes focus while the user is typing.
        self.product_entry = tk.Entry(
            product_frame,
            width=30,
            font=("Arial", 10),
            relief="solid",
            bd=1
        )

        self.product_entry.grid(
            row=1, column=0,
            padx=5, pady=5,
            sticky="ew"
        )

        self.product_entry.bind("<KeyRelease>", self.filter_products)
        self.product_entry.bind("<Down>", self.focus_search_results)
        self.product_entry.bind("<Escape>", self.hide_search_results)

        self.search_frame = tk.Frame(product_frame, bg="white")
        self.search_listbox = tk.Listbox(
            self.search_frame,
            font=("Arial", 10),
            height=5,
            activestyle="dotbox",
            exportselection=False
        )
        self.search_scrollbar = ttk.Scrollbar(
            self.search_frame,
            orient="vertical",
            command=self.search_listbox.yview
        )
        self.search_listbox.configure(
            yscrollcommand=self.search_scrollbar.set
        )
        self.search_listbox.pack(side="left", fill="both", expand=True)
        self.search_scrollbar.pack(side="right", fill="y")
        self.search_listbox.bind("<Double-Button-1>", self.select_search_result)
        self.search_listbox.bind("<Return>", self.select_search_result)
        self.search_listbox.bind("<Escape>", self.hide_search_results)

        tk.Label(
            product_frame,
            text="Quantity",
            bg="white"
        ).grid(row=0, column=1, sticky="w", padx=5)

        self.quantity_entry = ttk.Entry(
            product_frame,
            width=11
        )

        self.quantity_entry.grid(
            row=1, column=1,
            padx=5, pady=5
        )

        tk.Label(
            product_frame,
            text="Purchase Price",
            bg="white"
        ).grid(row=0, column=2, sticky="w", padx=5)

        self.price_entry = ttk.Entry(
            product_frame,
            width=13
        )

        self.price_entry.grid(
            row=1, column=2,
            padx=5, pady=5
        )

        tk.Label(
            product_frame,
            text="Selling Price",
            bg="white"
        ).grid(row=0, column=3, sticky="w", padx=5)

        self.selling_price_entry = ttk.Entry(
            product_frame,
            width=13
        )

        self.selling_price_entry.grid(
            row=1, column=3,
            padx=5, pady=5
        )

        self.add_button = tk.Button(
            product_frame,
            text="Add Product",
            bg="#2563EB",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            cursor="hand2",
            command=self.add_product
        )

        self.add_button.grid(
            row=1, column=4,
            padx=10,
            ipadx=10,
            ipady=5
        )

        # =====================================
        # PURCHASE PRODUCTS TABLE
        # =====================================

        table_frame = tk.Frame(
            self.frame,
            bg="white"
        )

        table_frame.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=5
        )

        columns = (
            "product",
            "quantity",
            "price",
            "selling_price",
            "total"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=9
        )

        self.table.heading(
            "product",
            text="Product Name"
        )

        self.table.heading(
            "quantity",
            text="Quantity"
        )

        self.table.heading(
            "price",
            text="Purchase Price"
        )

        self.table.heading(
            "selling_price",
            text="Selling Price"
        )

        self.table.heading(
            "total",
            text="Total"
        )

        self.table.column(
            "product",
            width=280,
            anchor="w"
        )

        self.table.column(
            "quantity",
            width=100,
            anchor="center"
        )

        self.table.column(
            "price",
            width=140,
            anchor="center"
        )

        self.table.column(
            "selling_price",
            width=140,
            anchor="center"
        )

        self.table.column(
            "total",
            width=140,
            anchor="center"
        )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.table.yview
        )

        self.table.configure(
            yscrollcommand=scrollbar.set
        )

        self.table.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(8, 0),
            pady=8
        )

        scrollbar.pack(
            side="right",
            fill="y",
            pady=8
        )

        # =====================================
        # TABLE CONTROLS
        # =====================================

        controls = tk.Frame(
            self.frame,
            bg="#F4F6F9"
        )

        controls.pack(
            fill="x",
            padx=30,
            pady=8
        )

        tk.Button(
            controls,
            text="Edit Selected",
            command=self.edit_selected,
            bg="#0891B2",
            fg="white",
            relief="flat",
            cursor="hand2"
        ).pack(side="left", padx=4, ipadx=8, ipady=5)

        tk.Button(
            controls,
            text="Remove Selected",
            command=self.remove_selected,
            bg="#DC2626",
            fg="white",
            relief="flat",
            cursor="hand2"
        ).pack(side="left", padx=4, ipadx=8, ipady=5)

        # =====================================
        # DISCOUNT AND TOTAL
        # =====================================

        bottom_frame = tk.Frame(
            self.frame,
            bg="#F4F6F9"
        )

        bottom_frame.pack(
            fill="x",
            padx=30,
            pady=(5, 20)
        )

        tk.Label(
            bottom_frame,
            text="Discount (₹)",
            font=("Arial", 10, "bold"),
            bg="#F4F6F9"
        ).pack(side="left")

        self.discount_entry = ttk.Entry(
            bottom_frame,
            width=12
        )

        self.discount_entry.pack(
            side="left",
            padx=8
        )

        self.discount_entry.insert(0, "0")

        self.discount_entry.bind(
            "<KeyRelease>",
            lambda event: self.update_total()
        )

        self.total_label = tk.Label(
            bottom_frame,
            text="Total: ₹0.00",
            font=("Arial", 17, "bold"),
            bg="#F4F6F9",
            fg="#16A34A"
        )

        self.total_label.pack(side="right", padx=15)

        tk.Button(
            bottom_frame,
            text="Save Purchase",
            command=self.save_purchase,
            bg="#16A34A",
            fg="white",
            font=("Arial", 11, "bold"),
            relief="flat",
            cursor="hand2"
        ).pack(side="right", ipadx=15, ipady=8)

    # =====================================
    # LOAD PRODUCTS FROM DATABASE
    # =====================================

    def load_products(self):

        try:

            with closing(get_connection()) as connection:

                products = connection.execute("""
                    SELECT id, name, purchase_price, selling_price
                    FROM products
                    WHERE is_active = 1
                    ORDER BY name
                """).fetchall()

            self.product_map = {}

            product_names = []

            for product_id, name, purchase_price, selling_price in products:

                display_name = f"{name} [ID: {product_id}]"

                product_names.append(display_name)

                self.product_map[display_name] = (
                    product_id,
                    name,
                    purchase_price,
                    selling_price
                )

            self.all_product_names = product_names

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

    # =====================================
    # FILTER PRODUCTS WHILE TYPING
    # =====================================

    def hide_search_results(self, event=None):
        self.search_frame.grid_forget()
        return "break"

    def focus_search_results(self, event=None):
        if self.search_frame.winfo_manager() and self.search_listbox.size() > 0:
            self.search_listbox.focus_set()
            self.search_listbox.selection_clear(0, tk.END)
            self.search_listbox.selection_set(0)
            self.search_listbox.activate(0)
        return "break"

    def filter_products(self, event=None):
        # Let navigation keys keep their normal behaviour.
        if event and event.keysym in ("Return", "KP_Enter", "Down", "Escape"):
            return

        query = self.product_entry.get().strip()
        self.search_listbox.delete(0, tk.END)
        self.search_results = []

        if not query:
            self.hide_search_results()
            return

        search_text = query.casefold()
        self.search_results = [
            display_name
            for display_name in self.all_product_names
            if search_text in display_name.casefold()
            or search_text in self.product_map[display_name][1].casefold()
        ][:30]

        for display_name in self.search_results:
            product_data = self.product_map[display_name]
            name = product_data[1]
            purchase_price = float(product_data[2] or 0)
            self.search_listbox.insert(
                tk.END,
                f"{name}  |  Purchase: ₹{purchase_price:.2f}"
            )

        if self.search_results:
            self.search_frame.grid(
                row=2, column=0, sticky="ew", padx=5, pady=(0, 5)
            )
        else:
            self.hide_search_results()

    def select_search_result(self, event=None):
        selection = self.search_listbox.curselection()
        if not selection:
            return "break"

        selected_name = self.search_results[selection[0]]
        self.hide_search_results()
        self.product_entry.delete(0, tk.END)
        self.product_entry.insert(0, selected_name)
        self.product_selected()
        self.quantity_entry.focus_set()
        return "break"

    # =====================================
    # PRODUCT SELECTED
    # =====================================

    def product_selected(self, event=None):

        selected = self.product_entry.get()

        if selected not in self.product_map:
            return

        product_id, name, purchase_price, selling_price = (
            self.product_map[selected]
        )

        self.price_entry.delete(0, tk.END)
        self.price_entry.insert(
            0,
            str(purchase_price or 0)
        )

        self.selling_price_entry.delete(0, tk.END)
        self.selling_price_entry.insert(
            0,
            str(selling_price or 0)
        )

    # =====================================
    # READ AND VALIDATE PRODUCT ENTRY
    # =====================================

    def get_product_entry(self):

        selected = self.product_entry.get().strip()

        # Allow an exact product name typed manually, even if the user
        # does not choose the full "Name [ID: ...]" suggestion.
        if selected not in self.product_map:
            exact_matches = [
                display_name
                for display_name, product_data in self.product_map.items()
                if product_data[1].strip().lower() == selected.lower()
            ]

            if len(exact_matches) == 1:
                selected = exact_matches[0]
                self.product_entry.delete(0, tk.END)
                self.product_entry.insert(0, selected)

        if selected not in self.product_map:

            messagebox.showwarning(
                "Select Product",
                "Select an existing product from the suggestions, or type its exact name."
            )

            return None

        try:

            quantity = float(self.quantity_entry.get())

            purchase_price = float(self.price_entry.get())

            selling_price = float(
                self.selling_price_entry.get()
            )

            if (
                not all(math.isfinite(value) for value in (
                    quantity,
                    purchase_price,
                    selling_price
                ))
                or quantity <= 0
                or purchase_price < 0
                or selling_price < 0
            ):
                raise ValueError

        except ValueError:

            messagebox.showwarning(
                "Invalid Details",
                "Enter a valid quantity, purchase price and selling price."
            )

            return None

        product_id, name, old_purchase, old_selling = (
            self.product_map[selected]
        )

        return {
            "product_id": product_id,
            "product_name": name,
            "quantity": quantity,
            "purchase_price": purchase_price,
            "selling_price": selling_price,
            "line_total": quantity * purchase_price
        }

    # =====================================
    # ADD PRODUCT
    # =====================================

    def add_product(self):

        if self.editing_index is not None:
            messagebox.showwarning(
                "Finish Editing",
                "Please update or finish editing the selected product first."
            )
            return

        item = self.get_product_entry()

        if item is None:
            return

        self.items.append(item)

        self.refresh_table()
        self.clear_product_fields()

    # =====================================
    # UPDATE PRODUCT ENTRY
    # =====================================

    def update_product(self):

        if self.editing_index is None:
            return

        item = self.get_product_entry()

        if item is None:
            return

        self.items[self.editing_index] = item

        self.editing_index = None

        self.refresh_table()
        self.clear_product_fields()

        self.add_button.config(
            text="Add Product",
            command=self.add_product
        )

    # =====================================
    # CLEAR PRODUCT ENTRY FIELDS
    # =====================================

    def clear_product_fields(self):

        self.product_entry.delete(0, tk.END)
        self.hide_search_results()

        self.quantity_entry.delete(0, tk.END)
        self.price_entry.delete(0, tk.END)
        self.selling_price_entry.delete(0, tk.END)

        self.quantity_entry.focus_set()

    # =====================================
    # REFRESH TABLE
    # =====================================

    def refresh_table(self):

        for row in self.table.get_children():
            self.table.delete(row)

        for index, item in enumerate(self.items):

            self.table.insert(
                "",
                "end",
                iid=str(index),
                values=(
                    item["product_name"],
                    f'{item["quantity"]:g}',
                    f'₹{item["purchase_price"]:.2f}',
                    f'₹{item["selling_price"]:.2f}',
                    f'₹{item["line_total"]:.2f}'
                )
            )

        self.update_total()

    # =====================================
    # EDIT SELECTED PRODUCT
    # =====================================

    def edit_selected(self):

        selected = self.table.selection()

        if not selected:

            messagebox.showwarning(
                "Select Product",
                "Please select a product to edit."
            )

            return

        index = int(selected[0])

        item = self.items[index]

        display_name = None

        for key, value in self.product_map.items():

            if value[0] == item["product_id"]:
                display_name = key
                break

        self.product_entry.delete(0, tk.END)
        self.product_entry.insert(0, display_name or "")

        self.quantity_entry.delete(0, tk.END)
        self.quantity_entry.insert(
            0,
            str(item["quantity"])
        )

        self.price_entry.delete(0, tk.END)
        self.price_entry.insert(
            0,
            str(item["purchase_price"])
        )

        self.selling_price_entry.delete(0, tk.END)
        self.selling_price_entry.insert(
            0,
            str(item["selling_price"])
        )

        self.editing_index = index

        self.add_button.config(
            text="Update Product",
            command=self.update_product
        )

    # =====================================
    # REMOVE SELECTED PRODUCT
    # =====================================

    def remove_selected(self):

        selected = self.table.selection()

        if not selected:

            messagebox.showwarning(
                "Select Product",
                "Please select a product to remove."
            )

            return

        index = int(selected[0])

        self.items.pop(index)

        self.editing_index = None

        self.add_button.config(
            text="Add Product",
            command=self.add_product
        )

        self.clear_product_fields()
        self.refresh_table()

    # =====================================
    # UPDATE TOTAL
    # =====================================

    def update_total(self):

        subtotal = sum(
            item["line_total"]
            for item in self.items
        )

        try:

            discount = float(
                self.discount_entry.get() or 0
            )

            if not math.isfinite(discount):
                discount = 0

        except ValueError:
            discount = 0

        total = subtotal - discount

        self.total_label.config(
            text=f"Total: ₹{total:.2f}"
        )

    # =====================================
    # SAVE PURCHASE
    # =====================================

    def save_purchase(self):

        if self.editing_index is not None:

            messagebox.showwarning(
                "Finish Editing",
                "Please click Update Product before saving the purchase."
            )

            return

        supplier = self.supplier_entry.get().strip()

        supplier_invoice = self.invoice_entry.get().strip()

        purchase_date = self.date_entry.get().strip()

        if not supplier:

            messagebox.showwarning(
                "Supplier Required",
                "Please enter the supplier name."
            )

            return

        if not self.items:

            messagebox.showwarning(
                "No Products",
                "Please add at least one product."
            )

            return

        try:

            datetime.strptime(
                purchase_date,
                "%Y-%m-%d"
            )

            discount = float(
                self.discount_entry.get() or 0
            )

            if not math.isfinite(discount) or discount < 0:
                raise ValueError

        except ValueError:

            messagebox.showwarning(
                "Invalid Details",
                "Check the purchase date and discount."
            )

            return

        subtotal = sum(
            item["line_total"]
            for item in self.items
        )

        if discount > subtotal:

            messagebox.showwarning(
                "Invalid Discount",
                "Discount cannot exceed the subtotal."
            )

            return

        grand_total = subtotal - discount

        purchase_datetime = (
            purchase_date + " " +
            datetime.now().strftime("%H:%M:%S")
        )

        connection = None

        try:

            connection = get_connection()

            # All purchase and product price changes
            # are committed together.

            with connection:

                next_id = connection.execute(
                    """
                    SELECT COALESCE(MAX(id), 0) + 1
                    FROM purchases
                    """
                ).fetchone()[0]

                purchase_number = f"PUR-{next_id:04d}"

                cursor = connection.execute("""
                    INSERT INTO purchases (
                        purchase_number,
                        supplier_name,
                        supplier_invoice_number,
                        purchase_datetime,
                        subtotal,
                        discount,
                        grand_total
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    purchase_number,
                    supplier,
                    supplier_invoice,
                    purchase_datetime,
                    subtotal,
                    discount,
                    grand_total
                ))

                purchase_id = cursor.lastrowid

                for item in self.items:

                    # Save purchase item and its price history
                    connection.execute("""
                        INSERT INTO purchase_items (
                            purchase_id,
                            product_id,
                            product_name,
                            quantity,
                            purchase_price,
                            selling_price,
                            line_total
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (
                        purchase_id,
                        item["product_id"],
                        item["product_name"],
                        item["quantity"],
                        item["purchase_price"],
                        item["selling_price"],
                        item["line_total"]
                    ))

                    # Update latest product prices.
                    # Stock is intentionally NOT changed.
                    connection.execute("""
                        UPDATE products
                        SET
                            purchase_price = ?,
                            selling_price = ?
                        WHERE id = ?
                    """, (
                        item["purchase_price"],
                        item["selling_price"],
                        item["product_id"]
                    ))

            messagebox.showinfo(
                "Purchase Saved",
                f"Purchase {purchase_number} saved successfully!\n\n"
                "Product purchase and selling prices have been updated."
            )

            self.clear_purchase()

            self.load_products()

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                f"Could not save purchase:\n{error}"
            )

        finally:

            if connection is not None:
                connection.close()

    # =====================================
    # CLEAR PURCHASE
    # =====================================

    def clear_purchase(self):

        self.supplier_entry.delete(0, tk.END)

        self.invoice_entry.delete(0, tk.END)

        self.date_entry.delete(0, tk.END)

        self.date_entry.insert(
            0,
            datetime.now().strftime("%Y-%m-%d")
        )

        self.discount_entry.delete(0, tk.END)
        self.discount_entry.insert(0, "0")

        self.items.clear()

        self.editing_index = None

        self.clear_product_fields()

        self.add_button.config(
            text="Add Product",
            command=self.add_product
        )

        self.refresh_table()

    # =====================================
    # SHOW AND HIDE
    # =====================================

    def show(self):

        self.frame.pack(
            fill="both",
            expand=True
        )

        self.load_products()

    def hide(self):

        self.frame.pack_forget()
