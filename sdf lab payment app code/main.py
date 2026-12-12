from datetime import datetime


# Class 1: User Registration
class User:
    def __init__(self, name, mobile, upi_id, pin):
        self.name = name
        self.mobile = mobile
        self.upi_id = upi_id
        self.pin = pin
        self.bank_account = None


# Class 2: Bank Account Management
class BankAccount:
    def __init__(self, bank_name, account_number, balance):
        self.bank_name = bank_name
        self.account_number = account_number
        self.balance = balance

    def check_balance(self):
        return self.balance

    def debit(self, amount):
        self.balance -= amount

    def credit(self, amount):
        self.balance += amount


# Class 3: Authentication
class Authentication:
    def verify_pin(self, user, entered_pin):
        return user.pin == entered_pin


# Class 4: Transaction Management
class Transaction:
    transaction_count = 0

    def __init__(self, sender, receiver, amount):
        Transaction.transaction_count += 1

        self.transaction_id = Transaction.transaction_count
        self.sender = sender
        self.receiver = receiver
        self.amount = amount
        self.date = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        self.status = "Successful"

    def display(self):
        print("Transaction ID:", self.transaction_id)
        print("From:", self.sender)
        print("To:", self.receiver)
        print("Amount: Rs.", self.amount)
        print("Date:", self.date)
        print("Status:", self.status)


# Class 5: BHIM Payment Application
class BHIMPaymentApp:

    def __init__(self):
        self.users = {}
        self.transactions = []
        self.auth = Authentication()

    # New User Registration
    def register(self):
        print("\n===== NEW USER REGISTRATION =====")

        name = input("Enter Name: ")
        mobile = input("Enter Mobile Number: ")

        if not mobile.isdigit() or len(mobile) != 10:
            print("Invalid mobile number!")
            return

        if mobile in self.users:
            print("User already registered!")
            return

        upi_id = input("Create UPI ID: ")

        if any(user.upi_id == upi_id for user in self.users.values()):
            print("UPI ID already exists!")
            return

        pin = input("Create 4-digit UPI PIN: ")

        if not pin.isdigit() or len(pin) != 4:
            print("PIN must contain exactly 4 digits!")
            return

        user = User(name, mobile, upi_id, pin)
        self.users[mobile] = user

        print("\nRegistration Successful!")
        print("Your UPI ID is:", upi_id)

    # User Login
    def login(self):
        print("\n===== USER LOGIN =====")

        mobile = input("Enter Mobile Number: ")
        pin = input("Enter UPI PIN: ")

        user = self.users.get(mobile)

        if user and self.auth.verify_pin(user, pin):
            print("\nLogin Successful!")
            print("Welcome,", user.name)
            self.user_menu(user)
        else:
            print("Invalid Mobile Number or PIN!")

    # Link Bank Account
    def link_bank_account(self, user):
        print("\n===== LINK BANK ACCOUNT =====")

        if user.bank_account is not None:
            print("Bank account already linked!")
            return

        bank_name = input("Enter Bank Name: ")
        account_number = input("Enter Account Number: ")

        try:
            balance = float(input("Enter Initial Balance: Rs. "))
        except ValueError:
            print("Invalid balance!")
            return

        if not account_number.isdigit() or balance < 0:
            print("Invalid account details!")
            return

        user.bank_account = BankAccount(
            bank_name, account_number, balance
        )

        print("Bank Account Linked Successfully!")

    # View User Profile
    def view_profile(self, user):
        print("\n===== USER PROFILE =====")
        print("Name:", user.name)
        print("Mobile:", user.mobile)
        print("UPI ID:", user.upi_id)

        if user.bank_account:
            print("Bank:", user.bank_account.bank_name)
            print("Account:", user.bank_account.account_number)
        else:
            print("Bank Account: Not Linked")

    # Check Bank Balance
    def check_balance(self, user):
        if user.bank_account is None:
            print("Please link your bank account first!")
            return

        print("Available Balance: Rs.",
              user.bank_account.check_balance())

    # Send Money
    def send_money(self, sender):
        print("\n===== SEND MONEY =====")

        if sender.bank_account is None:
            print("Please link your bank account first!")
            return

        receiver_upi = input("Enter Receiver UPI ID: ")

        receiver = next(
            (u for u in self.users.values()
             if u.upi_id == receiver_upi), None
        )

        if receiver is None:
            print("Receiver not found!")
            return

        if receiver == sender:
            print("Cannot transfer money to your own account!")
            return

        if receiver.bank_account is None:
            print("Receiver has not linked a bank account!")
            return

        try:
            amount = float(input("Enter Amount: Rs. "))
        except ValueError:
            print("Invalid amount!")
            return

        if amount <= 0:
            print("Amount must be greater than zero!")
            return

        entered_pin = input("Enter UPI PIN to confirm: ")

        if not self.auth.verify_pin(sender, entered_pin):
            print("Incorrect UPI PIN!")
            return

        if sender.bank_account.check_balance() < amount:
            print("Insufficient Balance!")
            return

        sender.bank_account.debit(amount)
        receiver.bank_account.credit(amount)

        transaction = Transaction(
            sender.upi_id, receiver.upi_id, amount
        )

        self.transactions.append(transaction)

        print("\nPayment Successful!")
        transaction.display()

    # Transaction History
    def transaction_history(self, user):
        print("\n===== TRANSACTION HISTORY =====")

        found = False

        for transaction in self.transactions:
            if (transaction.sender == user.upi_id or
                    transaction.receiver == user.upi_id):

                transaction.display()
                print("-------------------------")
                found = True

        if not found:
            print("No transactions found!")

    # Change UPI PIN
    def change_pin(self, user):
        print("\n===== CHANGE UPI PIN =====")

        old_pin = input("Enter Current PIN: ")

        if not self.auth.verify_pin(user, old_pin):
            print("Incorrect Current PIN!")
            return

        new_pin = input("Enter New 4-digit PIN: ")

        if not new_pin.isdigit() or len(new_pin) != 4:
            print("PIN must contain exactly 4 digits!")
            return

        user.pin = new_pin
        print("UPI PIN Changed Successfully!")

    # Logout
    def logout(self):
        print("\nYou have successfully logged out!")
        print("Thank you for using BHIM Payment App.")

    # User Dashboard
    def user_menu(self, user):

        while True:
            print("\n===== BHIM PAYMENT DASHBOARD =====")
            print("1. View Profile")
            print("2. Link Bank Account")
            print("3. Check Balance")
            print("4. Send Money")
            print("5. Transaction History")
            print("6. Change UPI PIN")
            print("7. Logout")

            choice = input("Enter Your Choice: ")

            if choice == "1":
                self.view_profile(user)

            elif choice == "2":
                self.link_bank_account(user)

            elif choice == "3":
                self.check_balance(user)

            elif choice == "4":
                self.send_money(user)

            elif choice == "5":
                self.transaction_history(user)

            elif choice == "6":
                self.change_pin(user)

            elif choice == "7":
                self.logout()
                break

            else:
                print("Invalid Choice! Try Again.")

    # Main Application
    def start(self):

        while True:
            print("\n========== BHIM PAYMENT APP ==========")
            print("1. Register")
            print("2. Login")
            print("3. Exit")

            choice = input("Enter Your Choice: ")

            if choice == "1":
                self.register()

            elif choice == "2":
                self.login()

            elif choice == "3":
                print("Thank you for using BHIM Payment App!")
                break

            else:
                print("Invalid Choice! Try Again.")


# Main Function
app = BHIMPaymentApp()
app.start()
