
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

from database.database import get_connection


class Products:

    def __init__(self, parent):
        self.parent = parent
        self.frame = tk.Frame(parent, bg="#F4F6F9")
        self.editing_id = None

        self.create_interface()
        self.load_products()

    def create_interface(self):

        tk.Label(
            self.frame,
            text="Product Management",
            font=("Arial", 24, "bold"),
            bg="#F4F6F9",
            fg="#172554"
        ).pack(anchor="w", padx=30, pady=(25, 5))

        tk.Label(
            self.frame,
            text="Add, manage and search your shop products",
            font=("Arial", 10),
            bg="#F4F6F9",
            fg="#64748B"
        ).pack(anchor="w", padx=30)

        form = tk.LabelFrame(
            self.frame,
            text=" Product Details ",
            font=("Arial", 11, "bold"),
            bg="white",
            padx=15,
            pady=15
        )
        form.pack(fill="x", padx=30, pady=20)

        self.entries = {}

        fields = [
            ("Barcode", "barcode"),
            ("Product Name", "name"),
            ("Category", "category"),
            ("Purchase Price", "purchase_price"),
            ("Selling Price", "selling_price"),
            ("Stock", "stock"),
            ("Low Stock Limit", "low_stock_limit")
        ]

        for index, (label, key) in enumerate(fields):

            row = index // 4
            column = (index % 4) * 2

            tk.Label(
                form,
                text=label,
                bg="white",
                font=("Arial", 9)
            ).grid(
                row=row * 2,
                column=column,
                sticky="w",
                padx=8,
                pady=5
            )

            entry = tk.Entry(
                form,
                font=("Arial", 10),
                width=20
            )

            entry.grid(
                row=row * 2 + 1,
                column=column,
                padx=8,
                pady=5,
                sticky="ew"
            )

            self.entries[key] = entry

        buttons = [
            ("Add Product", "#2563EB", self.add_product),
            ("Deactivate Selected", "#DC2626", self.deactivate_product),
            ("Edit Selected", "#D97706", self.edit_product),
            ("Update Product", "#0891B2", self.update_product),
        ]

        for index, (text, color, command) in enumerate(buttons):

            tk.Button(
                form,
                text=text,
                bg=color,
                fg="white",
                font=("Arial", 10, "bold"),
                relief="flat",
                cursor="hand2",
                command=command
            ).grid(
                row=4 + index // 2,
                column=(index % 2) * 2,
                columnspan=2,
                sticky="ew",
                padx=8,
                pady=8,
                ipady=7
            )

        search_frame = tk.Frame(
            self.frame,
            bg="#F4F6F9"
        )

        search_frame.pack(
            fill="x",
            padx=30,
            pady=(0, 10)
        )

        tk.Label(
            search_frame,
            text="Search:",
            font=("Arial", 11, "bold"),
            bg="#F4F6F9"
        ).pack(side="left", padx=(0, 10))

        self.search_entry = tk.Entry(
            search_frame,
            font=("Arial", 11)
        )

        self.search_entry.pack(
            side="left",
            fill="x",
            expand=True
        )

        self.search_entry.bind(
            "<KeyRelease>",
            lambda event: self.load_products()
        )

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
            "id", "barcode", "name", "category",
            "purchase", "selling", "stock"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        headings = {
            "id": "ID",
            "barcode": "Barcode",
            "name": "Product Name",
            "category": "Category",
            "purchase": "Purchase Price",
            "selling": "Selling Price",
            "stock": "Stock"
        }

        for column, heading in headings.items():
            self.table.heading(column, text=heading)

        self.table.column("id", width=40)
        self.table.column("barcode", width=120)
        self.table.column("name", width=180)
        self.table.column("category", width=100)
        self.table.column("purchase", width=100)
        self.table.column("selling", width=100)
        self.table.column("stock", width=70)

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
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

    def clear_form(self):

        for entry in self.entries.values():
            entry.delete(0, tk.END)

        self.editing_id = None

    def get_form_values(self):

        barcode = self.entries["barcode"].get().strip()
        name = self.entries["name"].get().strip()
        category = self.entries["category"].get().strip()

        if not barcode or not name:
            raise ValueError(
                "Barcode and Product Name are required."
            )

        purchase = float(
            self.entries["purchase_price"].get()
        )

        selling = float(
            self.entries["selling_price"].get()
        )

        stock = int(
            self.entries["stock"].get()
        )

        low_stock = int(
            self.entries["low_stock_limit"].get()
        )

        if purchase < 0 or selling <= 0:
            raise ValueError(
                "Prices must be valid. Selling price must be greater than zero."
            )

        if stock < 0 or low_stock < 0:
            raise ValueError(
                "Stock values cannot be negative."
            )

        return (
            barcode,
            name,
            category,
            purchase,
            selling,
            stock,
            low_stock
        )

    
    def add_product(self):

        try:
            values = self.get_form_values()

            with get_connection() as connection:

                existing = connection.execute(
                    """
                    SELECT id, is_active
                    FROM products
                    WHERE barcode = ?
                    """,
                    (values[0],)
                ).fetchone()

                if existing:

                    product_id, is_active = existing

                    if is_active == 1:
                        messagebox.showerror(
                            "Duplicate Barcode",
                            "This barcode already belongs to an active product."
                        )
                        return

                    confirm = messagebox.askyesno(
                        "Reactivate Product",
                        "This barcode belongs to a deactivated product.\n\n"
                        "Would you like to reactivate it?"
                    )

                    if not confirm:
                        return

                    connection.execute(
                        """
                        UPDATE products
                        SET name = ?,
                            category = ?,
                            purchase_price = ?,
                            selling_price = ?,
                            stock = ?,
                            low_stock_limit = ?,
                            is_active = 1
                        WHERE id = ?
                        """,
                        (
                            values[1],
                            values[2],
                            values[3],
                            values[4],
                            values[5],
                            values[6],
                            product_id
                        )
                    )

                    success_message = "Product reactivated successfully!"

                else:

                    connection.execute(
                        """
                        INSERT INTO products
                        (
                            barcode, name, category,
                            purchase_price, selling_price,
                            stock, low_stock_limit
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                        """,
                        values
                    )

                    success_message = "Product added successfully!"

            self.clear_form()
            self.load_products()

            messagebox.showinfo(
                "Success",
                success_message
            )

        except ValueError as error:
            messagebox.showerror(
                "Invalid Input",
                str(error)
            )

        except Exception as error:
            messagebox.showerror(
                "Error",
                f"Could not add product:\n{error}"
            )


    def load_products(self):

        search = self.search_entry.get().strip()

        with get_connection() as connection:

            products = connection.execute(
                """
                SELECT id, barcode, name, category,
                       purchase_price, selling_price, stock
                FROM products
                WHERE is_active = 1
                AND (barcode LIKE ? OR name LIKE ?)
                ORDER BY id DESC
                """,
                (f"%{search}%", f"%{search}%")
            ).fetchall()

        for item in self.table.get_children():
            self.table.delete(item)

        for product in products:
            self.table.insert(
                "",
                "end",
                values=product
            )

    def edit_product(self):

        selected = self.table.selection()

        if not selected:
            messagebox.showwarning(
                "No Selection",
                "Please select a product first."
            )
            return

        product = self.table.item(
            selected[0],
            "values"
        )

        product_id = product[0]

        with get_connection() as connection:

            details = connection.execute(
                """
                SELECT barcode, name, category,
                       purchase_price, selling_price,
                       stock, low_stock_limit
                FROM products
                WHERE id = ? AND is_active = 1
                """,
                (product_id,)
            ).fetchone()

        if not details:
            messagebox.showerror(
                "Error",
                "Product could not be found."
            )
            return

        self.editing_id = product_id

        for key, value in zip(
            self.entries.keys(),
            details
        ):
            self.entries[key].delete(0, tk.END)
            self.entries[key].insert(0, str(value))

    def update_product(self):

        if self.editing_id is None:
            messagebox.showwarning(
                "No Product Selected",
                "Select a product and click Edit Selected first."
            )
            return

        try:
            values = self.get_form_values()

            with get_connection() as connection:

                cursor = connection.execute(
                    """
                    UPDATE products
                    SET barcode = ?,
                        name = ?,
                        category = ?,
                        purchase_price = ?,
                        selling_price = ?,
                        stock = ?,
                        low_stock_limit = ?
                    WHERE id = ? AND is_active = 1
                    """,
                    values + (self.editing_id,)
                )

                if cursor.rowcount == 0:
                    raise ValueError(
                        "This product is no longer active."
                    )

            self.clear_form()
            self.load_products()

            messagebox.showinfo(
                "Success",
                "Product updated successfully!"
            )

        except ValueError as error:
            messagebox.showerror(
                "Invalid Input",
                str(error)
            )

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Duplicate Barcode",
                "Another product already uses this barcode."
            )

        except Exception as error:
            messagebox.showerror(
                "Error",
                f"Could not update product:\n{error}"
            )

    def deactivate_product(self):

        selected = self.table.selection()

        if not selected:
            messagebox.showwarning(
                "No Selection",
                "Please select a product first."
            )
            return

        product = self.table.item(
            selected[0],
            "values"
        )

        product_id = product[0]
        product_name = product[2]

        confirm = messagebox.askyesno(
            "Confirm Deactivation",
            f"Deactivate '{product_name}'?\n\n"
            "The product record will be preserved."
        )

        if not confirm:
            return

        with get_connection() as connection:

            connection.execute(
                """
                UPDATE products
                SET is_active = 0
                WHERE id = ? AND is_active = 1
                """,
                (product_id,)
            )

        if self.editing_id == product_id:
            self.clear_form()

        self.load_products()

        messagebox.showinfo(
            "Success",
            f"{product_name} has been deactivated."
        )

    def show(self):
        self.frame.pack(fill="both", expand=True)

    def hide(self):
        self.frame.pack_forget()
