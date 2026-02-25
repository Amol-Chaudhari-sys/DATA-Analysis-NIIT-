import customtkinter as ctk
import json
import os
import random
from datetime import datetime
from tkinter import messagebox

# ---------------- SETTINGS ----------------

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

DATA_FILE = "bank_data.json"


# ---------------- BANK LOGIC (OOP) ----------------

class BankSystem:
    def __init__(self):
        self.data = self.load_data()

    def load_data(self):
        if not os.path.exists(DATA_FILE):
            data = {
                "admins": {"admin": "admin123"},
                "users": {}
            }
            self.save_data_file(data)
            return data

        try:
            with open(DATA_FILE, "r") as file:
                return json.load(file)
        except:
            return {"admins": {"admin": "admin123"}, "users": {}}

    def save_data_file(self, data):
        with open(DATA_FILE, "w") as file:
            json.dump(data, file, indent=4)

    def save(self):
        self.save_data_file(self.data)

    def register_user(self, username, password):
        if username in self.data["users"]:
            return False

        account_number = str(random.randint(10000, 99999))

        self.data["users"][username] = {
            "password": password,
            "account_number": account_number,
            "balance": 0.0,
            "history": []
        }

        self.save()
        return account_number

    def login(self, username, password, role):
        if role == "Admin":
            return username in self.data["admins"] and self.data["admins"][username] == password

        if role == "User":
            return username in self.data["users"] and self.data["users"][username]["password"] == password

        return False

    def deposit(self, username, amount):
        self.data["users"][username]["balance"] += amount
        self.add_history(username, f"Deposited ${amount}")
        self.save()

    def withdraw(self, username, amount):
        if self.data["users"][username]["balance"] >= amount:
            self.data["users"][username]["balance"] -= amount
            self.add_history(username, f"Withdrew ${amount}")
            self.save()
            return True
        return False

    def get_balance(self, username):
        return self.data["users"][username]["balance"]

    def add_history(self, username, action):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.data["users"][username]["history"].append(f"{timestamp} - {action}")

    def get_history(self, username):
        return self.data["users"][username]["history"]


# ---------------- UI (OOP) ----------------

class BankApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.bank = BankSystem()
        self.current_user = None
        self.current_role = None

        self.title("Modern Bank System")
        self.geometry("500x600")

        self.show_login()

    def clear(self):
        for widget in self.winfo_children():
            widget.destroy()

    # ---------------- LOGIN SCREEN ----------------

    def show_login(self):
        self.clear()

        ctk.CTkLabel(self, text="Bank Login", font=("Arial", 26)).pack(pady=30)

        self.username_entry = ctk.CTkEntry(self, placeholder_text="Username")
        self.username_entry.pack(pady=10)

        self.password_entry = ctk.CTkEntry(self, placeholder_text="Password", show="*")
        self.password_entry.pack(pady=10)

        self.role_option = ctk.CTkOptionMenu(self, values=["User", "Admin"])
        self.role_option.pack(pady=10)

        ctk.CTkButton(self, text="Login", command=self.handle_login).pack(pady=10)
        ctk.CTkButton(self, text="Register (User)", command=self.handle_register).pack(pady=5)

    def handle_login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        role = self.role_option.get()

        if not username or not password:
            messagebox.showerror("Error", "All fields required")
            return

        if self.bank.login(username, password, role):
            self.current_user = username
            self.current_role = role
            self.show_dashboard()
        else:
            messagebox.showerror("Error", "Invalid Credentials")

    def handle_register(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            messagebox.showerror("Error", "All fields required")
            return

        account_number = self.bank.register_user(username, password)

        if account_number:
            messagebox.showinfo("Success", f"Account Created!\nAccount No: {account_number}")
        else:
            messagebox.showerror("Error", "Username already exists")

    # ---------------- DASHBOARD ----------------

    def show_dashboard(self):
        self.clear()

        ctk.CTkLabel(self, text=f"Welcome {self.current_user}", font=("Arial", 22)).pack(pady=20)

        if self.current_role == "User":
            ctk.CTkButton(self, text="Deposit", command=self.deposit_screen).pack(pady=8)
            ctk.CTkButton(self, text="Withdraw", command=self.withdraw_screen).pack(pady=8)
            ctk.CTkButton(self, text="Check Balance", command=self.show_balance).pack(pady=8)
            ctk.CTkButton(self, text="Transaction History", command=self.show_history).pack(pady=8)

        else:
            total_users = len(self.bank.data["users"])
            ctk.CTkLabel(self, text=f"Admin Panel\nTotal Users: {total_users}",
                         font=("Arial", 16)).pack(pady=20)

        ctk.CTkButton(self, text="Logout", command=self.show_login).pack(pady=30)

    # ---------------- USER ACTIONS ----------------

    def deposit_screen(self):
        amount = self.get_amount_input("Deposit Amount")
        if amount is None:
            return

        self.bank.deposit(self.current_user, amount)
        messagebox.showinfo("Success", "Deposit Successful")

    def withdraw_screen(self):
        amount = self.get_amount_input("Withdraw Amount")
        if amount is None:
            return

        if self.bank.withdraw(self.current_user, amount):
            messagebox.showinfo("Success", "Withdrawal Successful")
        else:
            messagebox.showerror("Error", "Insufficient Balance")

    def show_balance(self):
        balance = self.bank.get_balance(self.current_user)
        messagebox.showinfo("Balance", f"Current Balance: ${balance:.2f}")

    def show_history(self):
        history = self.bank.get_history(self.current_user)
        if not history:
            messagebox.showinfo("History", "No transactions yet.")
        else:
            messagebox.showinfo("Transaction History", "\n".join(history))

    # ---------------- HELPER ----------------

    def get_amount_input(self, title):
        dialog = ctk.CTkInputDialog(text="Enter amount:", title=title)
        value = dialog.get_input()

        if value is None:
            return None

        try:
            amount = float(value)
            if amount <= 0:
                raise ValueError
            return amount
        except:
            messagebox.showerror("Error", "Enter valid positive number")
            return None


# ---------------- RUN APP ----------------

if __name__ == "__main__":
    app = BankApp()
    app.mainloop()