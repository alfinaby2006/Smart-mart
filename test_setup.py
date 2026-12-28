import tkinter as tk
import sqlite3
import sys

print("Python:", sys.version)

connection = sqlite3.connect(":memory:")
print("SQLite: Working")

root = tk.Tk()
root.title("SmartMart POS - Setup Test")
root.geometry("450x250")

label = tk.Label(
    root,
    text="SmartMart POS",
    font=("Arial", 24, "bold")
)
label.pack(pady=40)

tk.Label(
    root,
    text="Development environment is ready!",
    font=("Arial", 11)
).pack()

root.mainloop()