import tkinter as tk
from tkinter import messagebox
import json
import os
import random

DATA_FILE = "bank_data.json"

# Load existing data
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as file:
            return json.load(file)
    return {}

# Save data
def save_data(data):
    with open(DATA_FILE, "w") as file:
        json.dump(data, file)

# Generate account number
def generate_account_number():
    return str(random.randint(10000, 99999))

# Create account
def create_account():
    name = entry_name.get()
    initial_deposit = entry_amount.get()

    if not name or not initial_deposit:
        messagebox.showerror("Error", "All fields are required!")
        return

    try:
        initial_deposit = float(initial_deposit)
    except ValueError:
        messagebox.showerror("Error", "Enter valid amount!")
        return

    data = load_data()
    acc_no = generate_account_number()

    data[acc_no] = {
        "name": name,
        "balance": initial_deposit
    }

    save_data(data)

    messagebox.showinfo("Success", f"Account created!\nAccount No: {acc_no}")
    entry_name.delete(0, tk.END)
    entry_amount.delete(0, tk.END)

# Deposit money
def deposit():
    acc_no = entry_acc.get()
    amount = entry_amount.get()

    data = load_data()

    if acc_no not in data:
        messagebox.showerror("Error", "Account not found!")
        return

    try:
        amount = float(amount)
    except ValueError:
        messagebox.showerror("Error", "Enter valid amount!")
        return

    data[acc_no]["balance"] += amount
    save_data(data)

    messagebox.showinfo("Success", "Deposit successful!")

# Withdraw money
def withdraw():
    acc_no = entry_acc.get()
    amount = entry_amount.get()

    data = load_data()

    if acc_no not in data:
        messagebox.showerror("Error", "Account not found!")
        return

    try:
        amount = float(amount)
    except ValueError:
        messagebox.showerror("Error", "Enter valid amount!")
        return

    if data[acc_no]["balance"] < amount:
        messagebox.showerror("Error", "Insufficient balance!")
        return

    data[acc_no]["balance"] -= amount
    save_data(data)

    messagebox.showinfo("Success", "Withdrawal successful!")

# Check balance
def check_balance():
    acc_no = entry_acc.get()
    data = load_data()

    if acc_no not in data:
        messagebox.showerror("Error", "Account not found!")
        return

    balance = data[acc_no]["balance"]
    messagebox.showinfo("Balance", f"Current Balance: {balance}")

# UI Setup
root = tk.Tk()
root.title("Mini Bank System")
root.geometry("400x400")

tk.Label(root, text="Mini Bank System", font=("Arial", 16, "bold")).pack(pady=10)

tk.Label(root, text="Account Number").pack()
entry_acc = tk.Entry(root)
entry_acc.pack()

tk.Label(root, text="Name (for new account)").pack()
entry_name = tk.Entry(root)
entry_name.pack()

tk.Label(root, text="Amount").pack()
entry_amount = tk.Entry(root)
entry_amount.pack()

tk.Button(root, text="Create Account", command=create_account).pack(pady=5)
tk.Button(root, text="Deposit", command=deposit).pack(pady=5)
tk.Button(root, text="Withdraw", command=withdraw).pack(pady=5)
tk.Button(root, text="Check Balance", command=check_balance).pack(pady=5)

root.mainloop()