import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
import os

# --------------- DELETE OLD BROKEN DATABASE ---------------
if os.path.exists("expenses.db"):
    os.remove("expenses.db")

# ------------------ DATABASE SETUP ------------------
def init_db():
    conn = sqlite3.connect("expenses.db")
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            date TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

# ------------------ ADD EXPENSE ------------------
def add_expense():
    amount = amount_entry.get()
    category = category_box.get()
    description = desc_entry.get()
    date = date_entry.get()

    if amount.strip() == "":
        messagebox.showerror("Error", "Amount is required!")
        return

    try:
        float(amount)
    except:
        messagebox.showerror("Error", "Amount must be a number!")
        return

    conn = sqlite3.connect("expenses.db")
    cur = conn.cursor()
    cur.execute("INSERT INTO expenses (amount, category, description, date) VALUES (?, ?, ?, ?)",
                (amount, category, description, date))
    conn.commit()
    conn.close()

    clear_inputs()
    load_table()

# ------------------ LOAD DATA ------------------
def load_table():
    for row in table.get_children():
        table.delete(row)

    conn = sqlite3.connect("expenses.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM expenses ORDER BY id DESC")
    rows = cur.fetchall()

    total_income = 0
    total_expense = 0

    for r in rows:
        table.insert("", tk.END, values=r)
        amt = float(r[1])
        if amt >= 0:
            total_income += amt
        else:
            total_expense += amt

    income_label.config(text=f"Total Income: ₹{total_income}")
    expense_label.config(text=f"Total Expense: ₹{abs(total_expense)}")

    conn.close()

# ------------------ DELETE ITEM ------------------
def delete_expense():
    try:
        selected = table.selection()[0]
        item_id = table.item(selected)["values"][0]

        conn = sqlite3.connect("expenses.db")
        cur = conn.cursor()
        cur.execute("DELETE FROM expenses WHERE id=?", (item_id,))
        conn.commit()
        conn.close()

        load_table()
    except:
        messagebox.showerror("Error", "Select an entry to delete!")

# ------------------ CLEAR INPUT ------------------
def clear_inputs():
    amount_entry.delete(0, tk.END)
    desc_entry.delete(0, tk.END)
    category_box.current(0)

# ------------------ GUI ------------------
init_db()
root = tk.Tk()
root.title("Expense Tracker App")
root.geometry("800x600")
root.configure(bg="#eef2f7")

tk.Label(root, text="Expense Tracker", font=("Arial", 22, "bold"),
         bg="#eef2f7", fg="#2b4c7e").pack(pady=10)

# ------------------ INPUT FRAME ------------------
input_frame = tk.Frame(root, bg="white", padx=15, pady=15, relief="groove", bd=3)
input_frame.pack(pady=10, fill="x")

tk.Label(input_frame, text="Amount (₹):", bg="white").grid(row=0, column=0)
amount_entry = tk.Entry(input_frame, width=15)
amount_entry.grid(row=0, column=1, padx=5)

tk.Label(input_frame, text="Category:", bg="white").grid(row=0, column=2)
category_box = ttk.Combobox(input_frame, values=["Food", "Travel", "Shopping", "Bills", "Other"], width=15)
category_box.grid(row=0, column=3)
category_box.current(0)

tk.Label(input_frame, text="Description:", bg="white").grid(row=1, column=0)
desc_entry = tk.Entry(input_frame, width=40)
desc_entry.grid(row=1, column=1, columnspan=3, sticky="w")

tk.Label(input_frame, text="Date:", bg="white").grid(row=2, column=0)
date_entry = DateEntry(input_frame, date_pattern="yyyy-mm-dd", width=12)
date_entry.grid(row=2, column=1)

add_btn = tk.Button(input_frame, text="Add Expense", bg="#28a745", fg="white",
                    padx=10, pady=5, command=add_expense)
add_btn.grid(row=2, column=3, pady=10)

# ------------------ SUMMARY LABELS ------------------
summary_frame = tk.Frame(root, bg="#eef2f7")
summary_frame.pack(pady=5)

income_label = tk.Label(summary_frame, text="Total Income: ₹0",
                        font=("Arial", 12, "bold"), bg="#eef2f7", fg="green")
income_label.grid(row=0, column=0, padx=20)

expense_label = tk.Label(summary_frame, text="Total Expense: ₹0",
                         font=("Arial", 12, "bold"), bg="#eef2f7", fg="red")
expense_label.grid(row=0, column=1, padx=20)

# ------------------ TABLE ------------------
table_frame = tk.Frame(root)
table_frame.pack(fill="both", expand=True, pady=10)

columns = ("ID", "Amount", "Category", "Description", "Date")
table = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)

for col in columns:
    table.heading(col, text=col)
    table.column(col, width=130)

table.pack(fill="both", expand=True)

# ------------------ DELETE BUTTON ------------------
delete_btn = tk.Button(root, text="Delete Selected", bg="#dc3545", fg="white",
                       padx=10, pady=5, command=delete_expense)
delete_btn.pack(pady=10)

load_table()
root.mainloop()
