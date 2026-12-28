
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from contextlib import closing
from datetime import datetime

from database.database import get_connection
from printing.receipt import generate_receipt, print_receipt


class Billing:

    def __init__(self, parent):
        self.parent = parent
        self.cart = {}
        self.pending_product = None
        self.search_results = []
        self.quantity_step = 0.250

        self.frame = tk.Frame(parent, bg="#F4F6F9")
        self.create_interface()

    def create_interface(self):
        tk.Label(
            self.frame,
            text="Billing / POS",
            font=("Arial", 24, "bold"),
            bg="#F4F6F9",
            fg="#172554"
        ).pack(anchor="w", padx=30, pady=(20, 3))

        tk.Label(
            self.frame,
            text="Scan products or search by name to create a customer bill",
            font=("Arial", 10),
            bg="#F4F6F9",
            fg="#64748B"
        ).pack(anchor="w", padx=30)

        scan_frame = tk.LabelFrame(
            self.frame,
            text=" Scan Product ",
            font=("Arial", 11, "bold"),
            bg="white",
            padx=15,
            pady=10
        )
        scan_frame.pack(fill="x", padx=30, pady=12)

        tk.Label(
            scan_frame,
            text="Barcode / Product Name",
            bg="white",
            font=("Arial", 10)
        ).grid(row=0, column=0, sticky="w")

        tk.Label(
            scan_frame,
            text="Quantity",
            bg="white",
            font=("Arial", 10)
        ).grid(row=0, column=1, sticky="w", padx=(15, 0))

        self.barcode_entry = tk.Entry(
            scan_frame,
            font=("Arial", 13),
            relief="solid",
            bd=1
        )
        self.barcode_entry.grid(
            row=1, column=0, sticky="ew", ipady=5, pady=(5, 3)
        )
        self.barcode_entry.bind("<Return>", self.find_product)
        self.barcode_entry.bind("<KeyRelease>", self.search_products)
        self.barcode_entry.bind("<Down>", self.focus_search_results)
        self.barcode_entry.bind("<Escape>", self.hide_search_results)

        self.quantity_entry = tk.Entry(
            scan_frame,
            font=("Arial", 13),
            width=10,
            relief="solid",
            bd=1
        )
        self.quantity_entry.grid(
            row=1, column=1, padx=(15, 0), ipady=5, pady=(5, 3)
        )
        self.quantity_entry.bind("<Return>", self.add_to_cart)

        self.search_frame = tk.Frame(scan_frame, bg="white")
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
        self.search_listbox.configure(yscrollcommand=self.search_scrollbar.set)
        self.search_listbox.pack(side="left", fill="both", expand=True)
        self.search_scrollbar.pack(side="right", fill="y")
        self.search_listbox.bind("<Double-Button-1>", self.select_search_result)
        self.search_listbox.bind("<Return>", self.select_search_result)
        self.search_listbox.bind("<Escape>", self.hide_search_results)

        self.product_info = tk.Label(
            scan_frame,
            text="Scan a barcode or type a product name to begin.",
            font=("Arial", 9),
            bg="white",
            fg="#64748B"
        )
        self.product_info.grid(
            row=3, column=0, columnspan=2, sticky="w", pady=(5, 0)
        )
        scan_frame.columnconfigure(0, weight=1)

        # Shopping cart
        cart_frame = tk.LabelFrame(
            self.frame,
            text=" Shopping Cart ",
            font=("Arial", 11, "bold"),
            bg="white",
            padx=12,
            pady=10
        )
        cart_frame.pack(fill="both", expand=True, padx=30, pady=(0, 10))

        columns = ("barcode", "product", "price", "quantity", "stock", "total")
        self.cart_table = ttk.Treeview(
            cart_frame,
            columns=columns,
            show="headings",
            height=7
        )

        headings = {
            "barcode": "Barcode",
            "product": "Product Name",
            "price": "Price",
            "quantity": "Quantity",
            "stock": "Stock (Info)",
            "total": "Amount"
        }

        for column, heading in headings.items():
            self.cart_table.heading(column, text=heading)

        self.cart_table.column("barcode", width=115)
        self.cart_table.column("product", width=200)
        self.cart_table.column("price", width=85, anchor="center")
        self.cart_table.column("quantity", width=85, anchor="center")
        self.cart_table.column("stock", width=90, anchor="center")
        self.cart_table.column("total", width=100, anchor="center")

        scrollbar = ttk.Scrollbar(
            cart_frame,
            orient="vertical",
            command=self.cart_table.yview
        )
        self.cart_table.configure(yscrollcommand=scrollbar.set)
        self.cart_table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Cart controls
        controls = tk.Frame(self.frame, bg="#F4F6F9")
        controls.pack(fill="x", padx=30, pady=(0, 10))

        buttons = [
            ("+ 1", self.increase_quantity),
            ("- 1", self.decrease_quantity),
            ("Edit Quantity", self.edit_quantity),
            ("Remove Item", self.remove_item),
            ("Clear Bill", self.clear_bill)
        ]

        for text, command in buttons:
            tk.Button(
                controls,
                text=text,
                font=("Arial", 9, "bold"),
                bg="white",
                fg="#172554",
                relief="solid",
                bd=1,
                padx=10,
                pady=5,
                command=command
            ).pack(side="left", padx=(0, 7))

        # Bottom section
        bottom = tk.Frame(self.frame, bg="#F4F6F9")
        bottom.pack(fill="x", padx=30, pady=(0, 15))

        payment_frame = tk.LabelFrame(
            bottom,
            text=" Payment Method ",
            font=("Arial", 10, "bold"),
            bg="white",
            padx=12,
            pady=7
        )
        payment_frame.pack(side="left", fill="y")

        self.payment_method = tk.StringVar(value="Cash")

        for method in ["Cash", "UPI", "Card"]:
            tk.Radiobutton(
                payment_frame,
                text=method,
                variable=self.payment_method,
                value=method,
                bg="white",
                font=("Arial", 9)
            ).pack(anchor="w")

        summary = tk.LabelFrame(
            bottom,
            text=" Billing Summary ",
            font=("Arial", 10, "bold"),
            bg="white",
            padx=15,
            pady=7
        )
        summary.pack(side="right", fill="y")

        self.item_count_label = tk.Label(
            summary,
            text="Total Quantity: 0",
            bg="white",
            font=("Arial", 10)
        )
        self.item_count_label.pack(anchor="e")

        self.subtotal_label = tk.Label(
            summary,
            text="Subtotal: ₹0.00",
            bg="white",
            font=("Arial", 10)
        )
        self.subtotal_label.pack(anchor="e")

        tk.Label(
            summary,
            text="Discount Amount (₹):",
            bg="white",
            font=("Arial", 10)
        ).pack(anchor="e", pady=(5, 2))

        self.discount_entry = tk.Entry(
            summary,
            font=("Arial", 11),
            width=12,
            justify="right"
        )
        self.discount_entry.pack(anchor="e")
        self.discount_entry.insert(0, "0")
        self.discount_entry.bind("<KeyRelease>", self.update_discount)

        self.discount_label = tk.Label(
            summary,
            text="Discount: ₹0.00",
            bg="white",
            font=("Arial", 10),
            fg="#DC2626"
        )
        self.discount_label.pack(anchor="e", pady=3)

        self.total_label = tk.Label(
            summary,
            text="GRAND TOTAL: ₹0.00",
            bg="white",
            fg="#172554",
            font=("Arial", 16, "bold")
        )
        self.total_label.pack(anchor="e", pady=5)

        tk.Button(
            summary,
            text="Complete Sale",
            font=("Arial", 10, "bold"),
            bg="#16A34A",
            fg="white",
            relief="flat",
            padx=18,
            pady=7,
            command=self.complete_sale
        ).pack(fill="x")

    @staticmethod
    def format_quantity(quantity):
        value = f"{float(quantity):.3f}".rstrip("0").rstrip(".")
        return value if value else "0"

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

    def search_products(self, event=None):
        if event and event.keysym in ("Return", "KP_Enter", "Down", "Escape"):
            return

        query = self.barcode_entry.get().strip()
        self.search_listbox.delete(0, tk.END)
        self.search_results = []

        if len(query) < 2 or query.isdigit():
            self.hide_search_results()
            return

        try:
            with closing(get_connection()) as connection:
                self.search_results = connection.execute(
                    """
                    SELECT id, barcode, name, selling_price, stock
                    FROM products
                    WHERE is_active = 1
                      AND (name LIKE ? OR barcode LIKE ?)
                    ORDER BY name
                    LIMIT 30
                    """,
                    (f"%{query}%", f"%{query}%")
                ).fetchall()

            for product in self.search_results:
                product_id, barcode, name, price, stock = product
                barcode_text = barcode if barcode else "No barcode"

                self.search_listbox.insert(
                    tk.END,
                    f"{name}  |  ₹{float(price):.2f}  |  {barcode_text}"
                )

            if self.search_results:
                self.search_frame.grid(
                    row=2, column=0, sticky="ew", pady=(2, 2)
                )
            else:
                self.hide_search_results()

        except Exception as error:
            self.hide_search_results()
            messagebox.showerror("Database Error", str(error))

    def select_search_result(self, event=None):
        selection = self.search_listbox.curselection()

        if not selection:
            return "break"

        index = selection[0]
        product = self.search_results[index]

        self.hide_search_results()
        self.load_pending_product(product)

        return "break"

    def find_product(self, event=None):
        search_text = self.barcode_entry.get().strip()

        if not search_text:
            return "break"

        try:
            with closing(get_connection()) as connection:
                product = connection.execute(
                    """
                    SELECT id, barcode, name, selling_price, stock
                    FROM products
                    WHERE barcode = ? AND is_active = 1
                    """,
                    (search_text,)
                ).fetchone()

                found_by_barcode = product is not None

                if not product:
                    matches = connection.execute(
                        """
                        SELECT id, barcode, name, selling_price, stock
                        FROM products
                        WHERE name LIKE ? AND is_active = 1
                        ORDER BY name
                        LIMIT 30
                        """,
                        (f"%{search_text}%",)
                    ).fetchall()

                    if len(matches) == 1:
                        product = matches[0]

                    elif len(matches) > 1:
                        self.search_results = matches
                        self.search_listbox.delete(0, tk.END)

                        for match in matches:
                            _, match_barcode, match_name, match_price, _ = match
                            barcode_text = match_barcode if match_barcode else "No barcode"

                            self.search_listbox.insert(
                                tk.END,
                                f"{match_name}  |  ₹{float(match_price):.2f}  |  {barcode_text}"
                            )

                        self.search_frame.grid(
                            row=2, column=0, sticky="ew", pady=(2, 2)
                        )
                        self.search_listbox.focus_set()
                        self.search_listbox.selection_set(0)
                        self.search_listbox.activate(0)

                        return "break"

            if not product:
                messagebox.showwarning(
                    "Product Not Found",
                    "No active product found with this barcode or name."
                )
                self.barcode_entry.delete(0, tk.END)
                self.barcode_entry.focus_set()
                return "break"

            self.hide_search_results()

            if found_by_barcode and product[0] in self.cart:
                self.cart[product[0]]["quantity"] += 1.0
                self.refresh_cart()
                self.barcode_entry.delete(0, tk.END)

                self.product_info.config(
                    text=f"{product[2]} quantity increased by 1.",
                    fg="#15803D"
                )
                self.barcode_entry.focus_set()

            else:
                self.load_pending_product(product)

        except Exception as error:
            messagebox.showerror("Database Error", str(error))

        return "break"

    def load_pending_product(self, product):
        product_id, barcode, name, price, stock = product

        self.pending_product = {
            "id": product_id,
            "barcode": barcode or "",
            "name": name,
            "price": float(price),
            "stock": int(stock or 0)
        }

        self.product_info.config(
            text=f"{name} | Price: ₹{float(price):.2f} | Enter quantity (e.g. 0.500)",
            fg="#15803D"
        )

        self.quantity_entry.delete(0, tk.END)
        self.quantity_entry.insert(0, "1")
        self.quantity_entry.focus_set()
        self.quantity_entry.select_range(0, tk.END)

    def add_to_cart(self, event=None):
        if not self.pending_product:
            self.barcode_entry.focus_set()
            return "break"

        try:
            quantity = float(self.quantity_entry.get().strip())

            if quantity <= 0:
                raise ValueError("Quantity must be greater than zero.")

            product = self.pending_product
            product_id = product["id"]

            if product_id in self.cart:
                self.cart[product_id]["quantity"] += quantity
            else:
                self.cart[product_id] = {**product, "quantity": quantity}

            self.pending_product = None
            self.barcode_entry.delete(0, tk.END)

            self.product_info.config(
                text="Product added. Scan or search for the next product.",
                fg="#15803D"
            )

            self.refresh_cart()
            self.barcode_entry.focus_set()

        except ValueError:
            messagebox.showwarning(
                "Invalid Quantity",
                "Enter a valid quantity greater than zero, such as 1, 0.500 or 1.250."
            )
            self.quantity_entry.focus_set()
            self.quantity_entry.select_range(0, tk.END)

        return "break"

    def calculate_subtotal(self):
        return sum(
            product["price"] * product["quantity"]
            for product in self.cart.values()
        )

    def refresh_cart(self):
        for item in self.cart_table.get_children():
            self.cart_table.delete(item)

        total_quantity = 0.0
        subtotal = 0.0

        for product_id, product in self.cart.items():
            quantity = product["quantity"]
            price = product["price"]
            line_total = price * quantity

            total_quantity += quantity
            subtotal += line_total

            self.cart_table.insert(
                "",
                "end",
                iid=str(product_id),
                values=(
                    product["barcode"],
                    product["name"],
                    f"₹{price:.2f}",
                    self.format_quantity(quantity),
                    product["stock"],
                    f"₹{line_total:.2f}"
                )
            )

        try:
            discount = float(self.discount_entry.get().strip() or 0)

            if discount < 0:
                raise ValueError

        except ValueError:
            self.item_count_label.config(
                text=f"Total Quantity: {self.format_quantity(total_quantity)}"
            )
            self.subtotal_label.config(text=f"Subtotal: ₹{subtotal:.2f}")
            self.discount_label.config(
                text="Invalid discount amount",
                fg="#DC2626"
            )
            self.total_label.config(
                text="Check discount",
                fg="#DC2626"
            )
            return

        self.item_count_label.config(
            text=f"Total Quantity: {self.format_quantity(total_quantity)}"
        )
        self.subtotal_label.config(text=f"Subtotal: ₹{subtotal:.2f}")

        if discount > subtotal:
            self.discount_label.config(
                text=f"Discount: ₹{discount:.2f}",
                fg="#DC2626"
            )
            self.total_label.config(
                text="Discount exceeds subtotal!",
                fg="#DC2626"
            )
            return

        grand_total = subtotal - discount

        self.discount_label.config(
            text=f"Discount: ₹{discount:.2f}",
            fg="#DC2626"
        )
        self.total_label.config(
            text=f"GRAND TOTAL: ₹{grand_total:.2f}",
            fg="#172554"
        )

    def update_discount(self, event=None):
        self.refresh_cart()

    def get_selected_product_id(self):
        selected = self.cart_table.selection()

        if not selected:
            messagebox.showwarning(
                "No Selection",
                "Please select a product in the cart first."
            )
            return None

        return int(selected[0])

    def increase_quantity(self):
        product_id = self.get_selected_product_id()

        if product_id is None:
            return

        self.cart[product_id]["quantity"] += 1
        self.refresh_cart()

    def decrease_quantity(self):
        product_id = self.get_selected_product_id()

        if product_id is None:
            return

        self.cart[product_id]["quantity"] -= 1

        if self.cart[product_id]["quantity"] <= 0.000001:
            del self.cart[product_id]
        else:
            self.cart[product_id]["quantity"] = round(
                self.cart[product_id]["quantity"], 3
            )

        self.refresh_cart()

    def edit_quantity(self):
        product_id = self.get_selected_product_id()

        if product_id is None:
            return

        product = self.cart[product_id]

        quantity_text = simpledialog.askstring(
            "Edit Quantity",
            f"Enter quantity for {product['name']} (0 to remove):",
            initialvalue=self.format_quantity(product["quantity"]),
            parent=self.frame
        )

        if quantity_text is None:
            return

        try:
            quantity = float(quantity_text.strip())

            if quantity < 0:
                raise ValueError

        except ValueError:
            messagebox.showwarning(
                "Invalid Quantity",
                "Enter a valid number, such as 0.500 or 1.250."
            )
            return

        if quantity == 0:
            del self.cart[product_id]
        else:
            product["quantity"] = quantity

        self.refresh_cart()

    def remove_item(self):
        product_id = self.get_selected_product_id()

        if product_id is None:
            return

        del self.cart[product_id]
        self.refresh_cart()

    def clear_bill(self):
        if not self.cart and not self.pending_product:
            return

        confirm = messagebox.askyesno(
            "Clear Bill",
            "Remove all products from this bill?"
        )

        if confirm:
            self.cart.clear()
            self.pending_product = None

            self.barcode_entry.delete(0, tk.END)
            self.quantity_entry.delete(0, tk.END)
            self.discount_entry.delete(0, tk.END)
            self.discount_entry.insert(0, "0")

            self.hide_search_results()

            self.product_info.config(
                text="Bill cleared. Scan a product to begin.",
                fg="#64748B"
            )

            self.refresh_cart()
            self.barcode_entry.focus_set()

    def complete_sale(self):
        """Save the sale first, then ask whether to print the receipt."""

        if not self.cart:
            messagebox.showwarning(
                "Empty Bill",
                "Add at least one product before completing the sale."
            )
            return

        try:
            discount = round(
                float(self.discount_entry.get().strip() or 0), 2
            )

            if discount < 0:
                raise ValueError

        except ValueError:
            messagebox.showwarning(
                "Invalid Discount",
                "Enter a valid discount amount."
            )
            self.discount_entry.focus_set()
            return

        subtotal = round(self.calculate_subtotal(), 2)

        if discount > subtotal:
            messagebox.showwarning(
                "Invalid Discount",
                "Discount cannot be greater than the subtotal."
            )
            self.discount_entry.focus_set()
            return

        grand_total = round(subtotal - discount, 2)
        payment_method = self.payment_method.get()

        if payment_method not in ("Cash", "UPI", "Card"):
            messagebox.showwarning(
                "Payment Method",
                "Please select Cash, UPI or Card."
            )
            return

        confirm = messagebox.askyesno(
            "Complete Sale",
            f"Subtotal: ₹{subtotal:.2f}\n"
            f"Discount: ₹{discount:.2f}\n"
            f"Grand Total: ₹{grand_total:.2f}\n"
            f"Payment: {payment_method}\n\n"
            "Save this sale?"
        )

        if not confirm:
            return

        connection = None

        try:
            connection = get_connection()
            connection.execute("BEGIN IMMEDIATE")

            next_number = connection.execute(
                "SELECT COALESCE(MAX(id), 0) + 1 FROM sales"
            ).fetchone()[0]

            invoice_number = f"PM-{next_number:04d}"
            sale_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            cursor = connection.execute(
                """
                INSERT INTO sales (
                    invoice_number,
                    sale_datetime,
                    subtotal,
                    discount,
                    grand_total,
                    payment_method
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    invoice_number,
                    sale_datetime,
                    subtotal,
                    discount,
                    grand_total,
                    payment_method
                )
            )

            sale_id = cursor.lastrowid

            for product in self.cart.values():
                quantity = round(float(product["quantity"]), 3)
                unit_price = round(float(product["price"]), 2)
                line_total = round(unit_price * quantity, 2)

                connection.execute(
                    """
                    INSERT INTO sale_items (
                        sale_id,
                        product_id,
                        barcode,
                        product_name,
                        unit_price,
                        quantity,
                        line_total
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        sale_id,
                        product["id"],
                        product["barcode"],
                        product["name"],
                        unit_price,
                        quantity,
                        line_total
                    )
                )

            # Commit the sale before asking about printing.
            connection.commit()

            self.last_saved_sale_id = sale_id
            self.last_saved_invoice_number = invoice_number

        except Exception as error:
            if connection is not None:
                connection.rollback()

            messagebox.showerror(
                "Sale Could Not Be Saved",
                "The bill was not saved. Your cart has been kept safe.\n\n"
                f"Details: {error}"
            )
            return

        finally:
            if connection is not None:
                connection.close()

        # Clear the cart only after successful database saving.
        self.cart.clear()
        self.pending_product = None

        self.barcode_entry.delete(0, tk.END)
        self.quantity_entry.delete(0, tk.END)
        self.discount_entry.delete(0, tk.END)
        self.discount_entry.insert(0, "0")

        self.hide_search_results()

        self.product_info.config(
            text=f"{invoice_number} saved. Ready for the next bill.",
            fg="#15803D"
        )

        self.refresh_cart()
        self.barcode_entry.focus_set()

        # Ask whether the customer wants a printed receipt.
        print_choice = messagebox.askyesno(
            "Sale Completed",
            f"Sale saved successfully!\n\n"
            f"Invoice: {invoice_number}\n"
            f"Grand Total: ₹{grand_total:.2f}\n"
            f"Payment: {payment_method}\n\n"
            "Would you like to print the receipt?",
            parent=self.frame
        )

        # Only generate and print the receipt if Yes is selected.
        if print_choice:
            try:
                pdf_path = generate_receipt(sale_id)
                print_receipt(pdf_path)

                messagebox.showinfo(
                    "Receipt",
                    "Receipt sent to the printer.",
                    parent=self.frame
                )

            except Exception as error:
                messagebox.showerror(
                    "Printing Error",
                    "The sale is safely saved in the database.\n\n"
                    "Receipt printing could not be completed.\n\n"
                    f"Details: {error}",
                    parent=self.frame
                )

    def show(self):
        self.frame.pack(fill="both", expand=True)
        self.barcode_entry.focus_set()

    def hide(self):
        self.frame.pack_forget()
