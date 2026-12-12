
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import hashlib
import os
import uuid
from datetime import datetime
from decimal import Decimal, InvalidOperation

# ---------------- DATABASE ----------------

DB_NAME = "bhim_gui_database.db"


def connect_db():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT UNIQUE NOT NULL,
            upi_id TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            balance INTEGER NOT NULL DEFAULT 100000
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            transaction_id TEXT PRIMARY KEY,
            sender_id INTEGER NOT NULL,
            receiver_id INTEGER NOT NULL,
            amount INTEGER NOT NULL,
            date_time TEXT NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY(sender_id) REFERENCES users(user_id),
            FOREIGN KEY(receiver_id) REFERENCES users(user_id)
        )
    """)

    conn.commit()
    conn.close()


# ---------------- PASSWORD SECURITY ----------------

def hash_password(password):
    salt = os.urandom(16)
    key = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt, 100000
    )
    return salt.hex() + ":" + key.hex()


def verify_password(password, stored_hash):
    try:
        salt, saved_key = stored_hash.split(":")
        key = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            bytes.fromhex(salt),
            100000
        )
        return key.hex() == saved_key
    except (ValueError, TypeError):
        return False


# ---------------- APPLICATION ----------------

class BHIMApp:

    def __init__(self, root):
        self.root = root
        self.root.title("BHIM Payment Application")
        self.root.geometry("950x650")
        self.root.minsize(850, 580)
        self.root.configure(bg="#F3F5FB")

        self.current_user = None

        self.purple = "#5146D8"
        self.dark = "#20233A"
        self.light = "#F3F5FB"

        self.setup_style()
        self.show_login()

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background="white",
            foreground=self.dark,
            rowheight=32,
            fieldbackground="white",
            font=("Arial", 10)
        )

        style.configure(
            "Treeview.Heading",
            background="#E8E9FA",
            foreground=self.dark,
            font=("Arial", 10, "bold")
        )

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def make_button(self, parent, text, command, color=None):
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color or self.purple,
            fg="white",
            activebackground="#3930A8",
            activeforeground="white",
            font=("Arial", 11, "bold"),
            relief="flat",
            cursor="hand2",
            padx=15,
            pady=10
        )

    def make_entry(self, parent, label, show=None):
        tk.Label(
            parent,
            text=label,
            bg="white",
            fg=self.dark,
            font=("Arial", 10, "bold")
        ).pack(anchor="w", pady=(10, 4))

        entry = tk.Entry(
            parent,
            font=("Arial", 12),
            relief="solid",
            bd=1,
            show=show
        )
        entry.pack(fill="x", ipady=8)
        return entry

    def make_card(self, parent):
        return tk.Frame(
            parent,
            bg="white",
            highlightbackground="#E1E4EF",
            highlightthickness=1
        )

    # ---------------- LOGIN ----------------

    def show_login(self):
        self.clear_window()

        main = tk.Frame(self.root, bg=self.light)
        main.pack(expand=True)

        tk.Label(
            main,
            text="BHIM",
            bg=self.light,
            fg=self.purple,
            font=("Arial", 34, "bold")
        ).pack(pady=(10, 0))

        tk.Label(
            main,
            text="DIGITAL PAYMENT APPLICATION",
            bg=self.light,
            fg=self.dark,
            font=("Arial", 11, "bold")
        ).pack(pady=(0, 20))

        card = self.make_card(main)
        card.pack(padx=40, ipadx=35, ipady=25)

        tk.Label(
            card,
            text="Welcome Back!",
            bg="white",
            fg=self.dark,
            font=("Arial", 21, "bold")
        ).pack(pady=(20, 5))

        tk.Label(
            card,
            text="Login to continue",
            bg="white",
            fg="gray",
            font=("Arial", 10)
        ).pack()

        self.login_upi = self.make_entry(card, "UPI ID")
        self.login_password = self.make_entry(
            card, "Password", show="*"
        )

        self.make_button(
            card, "LOGIN", self.login
        ).pack(fill="x", pady=(25, 10), padx=10)

        tk.Button(
            card,
            text="Create a New Account",
            command=self.show_register,
            bg="white",
            fg=self.purple,
            font=("Arial", 10, "bold"),
            relief="flat",
            cursor="hand2"
        ).pack(pady=(5, 20))

    # ---------------- REGISTRATION ----------------

    def show_register(self):
        self.clear_window()

        card = self.make_card(self.root)
        card.place(relx=0.5, rely=0.5, anchor="center", width=430)

        tk.Label(
            card,
            text="Create Account",
            bg="white",
            fg=self.purple,
            font=("Arial", 23, "bold")
        ).pack(pady=(25, 5))

        tk.Label(
            card,
            text="Enter your details to register",
            bg="white",
            fg="gray"
        ).pack(pady=(0, 10))

        self.reg_name = self.make_entry(card, "Full Name")
        self.reg_phone = self.make_entry(card, "10-digit Mobile Number")
        self.reg_upi = self.make_entry(card, "Create UPI ID")
        self.reg_password = self.make_entry(
            card, "Create Password", show="*"
        )

        self.make_button(
            card, "REGISTER", self.register
        ).pack(fill="x", padx=20, pady=(25, 10))

        tk.Button(
            card,
            text="Back to Login",
            command=self.show_login,
            bg="white",
            fg=self.purple,
            relief="flat",
            cursor="hand2"
        ).pack(pady=(5, 20))

    def register(self):
        name = self.reg_name.get().strip()
        phone = self.reg_phone.get().strip()
        upi = self.reg_upi.get().strip().lower()
        password = self.reg_password.get()

        if not name or not phone or not upi or not password:
            messagebox.showerror(
                "Error", "Please fill in all fields."
            )
            return

        if not name.replace(" ", "").isalpha():
            messagebox.showerror(
                "Error", "Enter a valid name."
            )
            return

        if not phone.isdigit() or len(phone) != 10:
            messagebox.showerror(
                "Error", "Enter a valid 10-digit mobile number."
            )
            return

        if "@" not in upi or upi.startswith("@") or upi.endswith("@"):
            messagebox.showerror(
                "Error", "Enter a valid UPI ID."
            )
            return

        if len(password) < 6:
            messagebox.showerror(
                "Error", "Password must contain at least 6 characters."
            )
            return

        conn = connect_db()

        try:
            conn.execute("""
                INSERT INTO users
                (name, phone, upi_id, password_hash, balance)
                VALUES (?, ?, ?, ?, ?)
            """, (
                name,
                phone,
                upi,
                hash_password(password),
                100000
            ))

            conn.commit()

            messagebox.showinfo(
                "Success",
                "Registration successful!\nInitial balance: Rs. 1000"
            )
            self.show_login()

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Registration Error",
                "Mobile number or UPI ID already exists."
            )

        finally:
            conn.close()

    # ---------------- LOGIN CHECK ----------------

    def login(self):
        upi = self.login_upi.get().strip().lower()
        password = self.login_password.get()

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE upi_id = ?",
            (upi,)
        )
        user = cursor.fetchone()
        conn.close()

        if user and verify_password(password, user[4]):
            self.current_user = user[0]
            self.show_dashboard()
        else:
            messagebox.showerror(
                "Login Failed",
                "Invalid UPI ID or password."
            )

    # ---------------- DASHBOARD ----------------

    def show_dashboard(self):
        self.clear_window()

        header = tk.Frame(
            self.root, bg=self.dark, height=75
        )
        header.pack(fill="x")

        tk.Label(
            header,
            text="BHIM PAYMENT",
            bg=self.dark,
            fg="white",
            font=("Arial", 20, "bold")
        ).pack(side="left", padx=25, pady=18)

        tk.Button(
            header,
            text="LOGOUT",
            command=self.logout,
            bg="#E74C3C",
            fg="white",
            relief="flat",
            font=("Arial", 10, "bold"),
            padx=15,
            pady=8
        ).pack(side="right", padx=25, pady=15)

        user = self.get_current_user()

        tk.Label(
            self.root,
            text="Welcome, " + user[1] + "!",
            bg=self.light,
            fg=self.dark,
            font=("Arial", 23, "bold")
        ).pack(anchor="w", padx=30, pady=(25, 5))

        tk.Label(
            self.root,
            text="Manage your digital payments easily.",
            bg=self.light,
            fg="gray",
            font=("Arial", 11)
        ).pack(anchor="w", padx=30)

        balance_card = tk.Frame(
            self.root, bg=self.purple
        )
        balance_card.pack(fill="x", padx=30, pady=25)

        tk.Label(
            balance_card,
            text="AVAILABLE BALANCE",
            bg=self.purple,
            fg="white",
            font=("Arial", 11, "bold")
        ).pack(anchor="w", padx=25, pady=(18, 5))

        self.balance_label = tk.Label(
            balance_card,
            text="",
            bg=self.purple,
            fg="white",
            font=("Arial", 28, "bold")
        )
        self.balance_label.pack(anchor="w", padx=25, pady=(0, 18))

        self.refresh_balance()

        actions = tk.Frame(self.root, bg=self.light)
        actions.pack(fill="x", padx=30)

        buttons = [
            ("Send Money", self.show_send_money),
            ("Transaction History", self.show_history),
            ("Check Balance", self.check_balance),
            ("Transaction Status", self.show_status)
        ]

        for i, (label, command) in enumerate(buttons):
            btn = self.make_button(actions, label, command)
            btn.grid(
                row=i // 2,
                column=i % 2,
                padx=10,
                pady=10,
                sticky="ew"
            )

        actions.columnconfigure(0, weight=1)
        actions.columnconfigure(1, weight=1)

        tk.Label(
            self.root,
            text="Demo application - No real bank connection",
            bg=self.light,
            fg="gray",
            font=("Arial", 9)
        ).pack(side="bottom", pady=15)

    def get_current_user(self):
        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE user_id = ?",
            (self.current_user,)
        )

        user = cursor.fetchone()
        conn.close()
        return user

    def refresh_balance(self):
        user = self.get_current_user()
        if user:
            balance = Decimal(user[5]) / Decimal(100)
            self.balance_label.config(
                text=f"Rs. {balance:,.2f}"
            )

    def check_balance(self):
        user = self.get_current_user()
        balance = Decimal(user[5]) / Decimal(100)

        messagebox.showinfo(
            "Account Balance",
            f"Available Balance: Rs. {balance:,.2f}"
        )

    # ---------------- SEND MONEY ----------------

    def show_send_money(self):
        window = tk.Toplevel(self.root)
        window.title("Send Money")
        window.geometry("420x400")
        window.configure(bg="white")
        window.resizable(False, False)

        tk.Label(
            window,
            text="Send Money",
            bg="white",
            fg=self.purple,
            font=("Arial", 23, "bold")
        ).pack(pady=25)

        tk.Label(
            window,
            text="Receiver UPI ID",
            bg="white",
            font=("Arial", 11, "bold")
        ).pack(anchor="w", padx=35)

        receiver_entry = tk.Entry(
            window, font=("Arial", 12), bd=1, relief="solid"
        )
        receiver_entry.pack(fill="x", padx=35, ipady=8, pady=8)

        tk.Label(
            window,
            text="Amount (Rs.)",
            bg="white",
            font=("Arial", 11, "bold")
        ).pack(anchor="w", padx=35, pady=(15, 0))

        amount_entry = tk.Entry(
            window, font=("Arial", 12), bd=1, relief="solid"
        )
        amount_entry.pack(fill="x", padx=35, ipady=8, pady=8)

        def perform_transfer():
            receiver_upi = receiver_entry.get().strip().lower()
            amount_text = amount_entry.get().strip()

            if not receiver_upi or not amount_text:
                messagebox.showerror(
                    "Error", "Please fill in all fields.",
                    parent=window
                )
                return

            try:
                amount = Decimal(amount_text)

                if not amount.is_finite() or amount <= 0:
                    raise ValueError

                amount_paise = int(amount * 100)

                if Decimal(amount_paise) != amount * 100:
                    raise ValueError

            except (InvalidOperation, ValueError, OverflowError):
                messagebox.showerror(
                    "Invalid Amount",
                    "Enter a valid positive amount with up to 2 decimal places.",
                    parent=window
                )
                return

            conn = connect_db()

            try:
                conn.execute("BEGIN IMMEDIATE")

                sender = conn.execute(
                    "SELECT user_id, upi_id, balance FROM users WHERE user_id = ?",
                    (self.current_user,)
                ).fetchone()

                receiver = conn.execute(
                    "SELECT user_id, upi_id FROM users WHERE upi_id = ?",
                    (receiver_upi,)
                ).fetchone()

                if not receiver:
                    conn.rollback()
                    messagebox.showerror(
                        "Payment Failed",
                        "Receiver UPI ID not found.",
                        parent=window
                    )
                    return

                if sender[0] == receiver[0]:
                    conn.rollback()
                    messagebox.showerror(
                        "Payment Failed",
                        "You cannot send money to yourself.",
                        parent=window
                    )
                    return

                if sender[2] < amount_paise:
                    conn.rollback()
                    messagebox.showerror(
                        "Payment Failed",
                        "Insufficient balance.",
                        parent=window
                    )
                    return

                transaction_id = str(uuid.uuid4())

                conn.execute(
                    "UPDATE users SET balance = balance - ? WHERE user_id = ?",
                    (amount_paise, sender[0])
                )

                conn.execute(
                    "UPDATE users SET balance = balance + ? WHERE user_id = ?",
                    (amount_paise, receiver[0])
                )

                conn.execute("""
                    INSERT INTO transactions
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    transaction_id,
                    sender[0],
                    receiver[0],
                    amount_paise,
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "SUCCESS"
                ))

                conn.commit()

                self.refresh_balance()
                window.destroy()

                messagebox.showinfo(
                    "Payment Successful",
                    f"Payment completed successfully!\n\n"
                    f"Amount: Rs. {amount:,.2f}\n"
                    f"Receiver: {receiver[1]}\n"
                    f"Transaction ID:\n{transaction_id}"
                )

            except sqlite3.Error as error:
                conn.rollback()
                messagebox.showerror(
                    "Database Error", str(error),
                    parent=window
                )

            finally:
                conn.close()

        self.make_button(
            window, "CONFIRM PAYMENT", perform_transfer
        ).pack(fill="x", padx=35, pady=25)

    # ---------------- TRANSACTION HISTORY ----------------

    def show_history(self):
        window = tk.Toplevel(self.root)
        window.title("Transaction History")
        window.geometry("850x450")

        tk.Label(
            window,
            text="Transaction History",
            font=("Arial", 22, "bold"),
            fg=self.purple
        ).pack(pady=15)

        columns = (
            "ID", "Type", "UPI ID", "Amount", "Date", "Status"
        )

        tree = ttk.Treeview(
            window, columns=columns, show="headings"
        )

        widths = [180, 90, 150, 100, 170, 90]

        for col, width in zip(columns, widths):
            tree.heading(col, text=col)
            tree.column(col, width=width, anchor="center")

        tree.pack(fill="both", expand=True, padx=15, pady=15)

        conn = connect_db()

        records = conn.execute("""
            SELECT t.transaction_id,
                   t.sender_id,
                   t.receiver_id,
                   t.amount,
                   t.date_time,
                   t.status,
                   s.upi_id,
                   r.upi_id
            FROM transactions t
            JOIN users s ON t.sender_id = s.user_id
            JOIN users r ON t.receiver_id = r.user_id
            WHERE t.sender_id = ? OR t.receiver_id = ?
            ORDER BY t.date_time DESC
        """, (self.current_user, self.current_user)).fetchall()

        conn.close()

        for row in records:
            if row[1] == self.current_user:
                transaction_type = "Sent"
                other_upi = row[7]
            else:
                transaction_type = "Received"
                other_upi = row[6]

            tree.insert("", "end", values=(
                row[0],
                transaction_type,
                other_upi,
                f"Rs. {row[3] / 100:.2f}",
                row[4],
                row[5]
            ))

    # ---------------- TRANSACTION STATUS ----------------

    def show_status(self):
        window = tk.Toplevel(self.root)
        window.title("Transaction Status")
        window.geometry("480x300")
        window.configure(bg="white")
        window.resizable(False, False)

        tk.Label(
            window,
            text="Check Transaction Status",
            bg="white",
            fg=self.purple,
            font=("Arial", 20, "bold")
        ).pack(pady=25)

        tk.Label(
            window,
            text="Enter Transaction ID",
            bg="white",
            font=("Arial", 11, "bold")
        ).pack(pady=5)

        transaction_entry = tk.Entry(
            window, font=("Arial", 11), width=42
        )
        transaction_entry.pack(ipady=8, pady=10)

        def check_status():
            transaction_id = transaction_entry.get().strip()

            if not transaction_id:
                messagebox.showerror(
                    "Error", "Enter a transaction ID.",
                    parent=window
                )
                return

            conn = connect_db()

            record = conn.execute("""
                SELECT transaction_id, amount, date_time, status
                FROM transactions
                WHERE transaction_id = ?
                AND (sender_id = ? OR receiver_id = ?)
            """, (
                transaction_id,
                self.current_user,
                self.current_user
            )).fetchone()

            conn.close()

            if record:
                messagebox.showinfo(
                    "Transaction Details",
                    f"Transaction ID: {record[0]}\n"
                    f"Amount: Rs. {record[1] / 100:.2f}\n"
                    f"Date: {record[2]}\n"
                    f"Status: {record[3]}",
                    parent=window
                )
            else:
                messagebox.showerror(
                    "Not Found",
                    "Transaction not found.",
                    parent=window
                )

        self.make_button(
            window, "CHECK STATUS", check_status
        ).pack(pady=20)

    # ---------------- LOGOUT ----------------

    def logout(self):
        self.current_user = None
        self.show_login()
        messagebox.showinfo(
            "Logout",
            "You have been logged out successfully."
        )


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":
    create_tables()

    root = tk.Tk()
    app = BHIMApp(root)
    root.mainloop()
