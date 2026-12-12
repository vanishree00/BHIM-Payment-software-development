import sqlite3
import hashlib
import os
import uuid
from datetime import datetime

DB_NAME = "bhim_database.db"


# 1. Database Connection
def connect_db():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# 2. Create Database Tables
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
            balance INTEGER DEFAULT 100000
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            transaction_id TEXT PRIMARY KEY,
            sender_id INTEGER,
            receiver_id INTEGER,
            amount INTEGER NOT NULL,
            date_time TEXT NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY(sender_id) REFERENCES users(user_id),
            FOREIGN KEY(receiver_id) REFERENCES users(user_id)
        )
    """)

    conn.commit()
    conn.close()


# 3. Password Hashing
def hash_password(password):
    salt = os.urandom(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt, 100000
    )
    return salt.hex() + ":" + password_hash.hex()


def verify_password(password, stored_hash):
    salt, original_hash = stored_hash.split(":")
    new_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), bytes.fromhex(salt), 100000
    )
    return new_hash.hex() == original_hash


# 4. User Registration
def register_user():
    print("\n--- User Registration ---")

    name = input("Enter your name: ").strip()
    phone = input("Enter 10-digit mobile number: ").strip()
    upi_id = input("Create UPI ID: ").strip()
    password = input("Create password: ")

    if not name or not name.replace(" ", "").isalpha():
        print("Invalid name!")
        return

    if not (phone.isdigit() and len(phone) == 10):
        print("Invalid mobile number!")
        return

    if "@" not in upi_id or upi_id.startswith("@"):
        print("Invalid UPI ID!")
        return

    if len(password) < 6:
        print("Password must contain at least 6 characters.")
        return

    password_hash = hash_password(password)

    try:
        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO users
            (name, phone, upi_id, password_hash)
            VALUES (?, ?, ?, ?)
        """, (name, phone, upi_id, password_hash))

        conn.commit()
        print("Registration successful!")
        print("Your demo starting balance is Rs. 1000.")

    except sqlite3.IntegrityError:
        print("Mobile number or UPI ID already exists.")

    finally:
        conn.close()


# 5. User Login
def login_user():
    print("\n--- User Login ---")

    upi_id = input("Enter UPI ID: ").strip()
    password = input("Enter password: ")

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE upi_id = ?", (upi_id,)
    )

    user = cursor.fetchone()
    conn.close()

    if user and verify_password(password, user[4]):
        print("\nLogin successful!")
        print("Welcome,", user[1])
        return user[0]

    print("Invalid UPI ID or password.")
    return None


# 6. Check Account Balance
def check_balance(user_id):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT balance FROM users WHERE user_id = ?",
        (user_id,)
    )

    result = cursor.fetchone()
    conn.close()

    if result:
        print(f"\nAvailable Balance: Rs. {result[0] / 100:.2f}")


# 7. Send Money
def send_money(sender_id):
    print("\n--- Send Money ---")

    receiver_upi = input("Enter receiver UPI ID: ").strip()

    try:
        amount_rupees = float(input("Enter amount: Rs. "))

        if not amount_rupees > 0:
            print("Amount must be greater than zero.")
            return

        if not amount_rupees < 100000000:
            print("Invalid amount.")
            return

        amount = round(amount_rupees * 100)

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT user_id FROM users WHERE upi_id = ?",
            (receiver_upi,)
        )
        receiver = cursor.fetchone()

        if receiver is None:
            print("Receiver UPI ID not found.")
            conn.close()
            return

        receiver_id = receiver[0]

        if sender_id == receiver_id:
            print("You cannot send money to yourself.")
            conn.close()
            return

        cursor.execute(
            "SELECT balance FROM users WHERE user_id = ?",
            (sender_id,)
        )
        sender = cursor.fetchone()

        if sender[0] < amount:
            print("Insufficient balance!")
            conn.close()
            return

        # Update both balances and transaction record atomically
        with conn:
            cursor.execute("""
                UPDATE users
                SET balance = balance - ?
                WHERE user_id = ? AND balance >= ?
            """, (amount, sender_id, amount))

            if cursor.rowcount != 1:
                raise ValueError("Payment could not be processed.")

            cursor.execute("""
                UPDATE users
                SET balance = balance + ?
                WHERE user_id = ?
            """, (amount, receiver_id))

            transaction_id = str(uuid.uuid4())[:12].upper()

            cursor.execute("""
                INSERT INTO transactions
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                transaction_id,
                sender_id,
                receiver_id,
                amount,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "Success"
            ))

        print("\nPayment Successful!")
        print("Transaction ID:", transaction_id)
        print(f"Amount: Rs. {amount / 100:.2f}")

        conn.close()

    except ValueError as e:
        print("Invalid payment:", e)

    except (sqlite3.Error, OverflowError):
        print("Payment failed due to a database error.")


# 8. Transaction History
def transaction_history(user_id):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT transaction_id, amount, date_time, status
        FROM transactions
        WHERE sender_id = ? OR receiver_id = ?
        ORDER BY date_time DESC
    """, (user_id, user_id))

    records = cursor.fetchall()
    conn.close()

    print("\n--- Transaction History ---")

    if not records:
        print("No transactions found.")
        return

    for record in records:
        print("\nTransaction ID:", record[0])
        print(f"Amount: Rs. {record[1] / 100:.2f}")
        print("Date:", record[2])
        print("Status:", record[3])


# 9. Check Transaction Status
def check_transaction_status(user_id):
    transaction_id = input("Enter Transaction ID: ").strip()

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT status FROM transactions
        WHERE transaction_id = ?
        AND (sender_id = ? OR receiver_id = ?)
    """, (transaction_id, user_id, user_id))

    result = cursor.fetchone()
    conn.close()

    if result:
        print("Transaction Status:", result[0])
    else:
        print("Transaction not found.")


# 10. User Dashboard
def user_dashboard(user_id):

    while True:
        print("\n========== BHIM PAYMENT APPLICATION ==========")
        print("1. Check Account Balance")
        print("2. Send Money")
        print("3. Transaction History")
        print("4. Check Transaction Status")
        print("5. Logout")

        choice = input("Enter your choice: ")

        if choice == "1":
            check_balance(user_id)

        elif choice == "2":
            send_money(user_id)

        elif choice == "3":
            transaction_history(user_id)

        elif choice == "4":
            check_transaction_status(user_id)

        elif choice == "5":
            print("Logged out successfully.")
            break

        else:
            print("Invalid choice! Please try again.")


# 11. Main Function
def main():

    create_tables()

    while True:
        print("\n======================================")
        print("       BHIM PAYMENT APPLICATION")
        print("======================================")
        print("1. Register User")
        print("2. Login")
        print("3. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            register_user()

        elif choice == "2":
            user_id = login_user()

            if user_id is not None:
                user_dashboard(user_id)

        elif choice == "3":
            print("Thank you for using BHIM Payment Application!")
            break

        else:
            print("Invalid choice! Please try again.")


if __name__ == "__main__":
    main()
