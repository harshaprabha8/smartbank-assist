
from decimal import Decimal, InvalidOperation

from src.utils.banking_service import (
    get_customer,
    get_account_balance,
    get_transactions,
    deposit,
    withdraw,
    transfer,
    monthly_statement,
    get_daily_withdrawal_limit,
    flag_for_review,
    get_card_details,
    validate_card
)

from src.utils.data_loader import (
    load_accounts,
    load_transactions,
    load_customers,
    load_cards
)

from src.utils.statement_exporter import export_statement_pdf


# ============================================================
# COMMON HELPER FUNCTIONS
# ============================================================

def _money(value):
    try:
        return f"${Decimal(str(value)):,.2f}"
    except (InvalidOperation, ValueError, TypeError):
        return "$0.00"


def _display_customer(customer):
    print("\n========== CUSTOMER DETAILS ==========")
    print("Customer Id:", customer.get("customer_id", "Not available"))
    print(
        "Customer Name:",
        f"{customer.get('first_name', '')} "
        f"{customer.get('last_name', '')}".strip()
    )

    for label, key in (
        ("State", "state"),
        ("Customer Since", "customer_since"),
        ("Risk Category", "risk_category")
    ):
        print(f"{label}:", customer.get(key, "Not available"))


def _view_all_customers():
    customers = load_customers()

    print("\n========== ALL CUSTOMERS ==========")
    print(f"Total Customers: {len(customers)}")

    if not customers:
        print("No customers found.")

    for customer in customers:
        name = (
            f"{customer.get('first_name', '')} "
            f"{customer.get('last_name', '')}"
        ).strip()

        print(
            f"{customer.get('customer_id', 'N/A')} | "
            f"{name} | "
            f"{customer.get('state', 'N/A')} | "
            f"{customer.get('risk_category', 'N/A')}"
        )

    print(
        f"Displaying {len(customers)} of "
        f"{len(customers)} customers."
    )


def _display_account(account):
    print("\n========== ACCOUNT DETAILS ==========")

    for label, key in (
        ("Account ID", "account_id"),
        ("Customer ID", "customer_id"),
        ("Account Type", "account_type"),
        ("Balance", "balance"),
        ("Status", "status"),
        ("Opened Date", "opened_date")
    ):
        if key in account:
            if key == "balance":
                try:
                    Decimal(str(account[key]))
                    value = _money(account[key])
                except (InvalidOperation, ValueError, TypeError):
                    value = account[key]
            else:
                value = account[key]

            print(f"{label}: {value}")


def _view_all_accounts():
    accounts = load_accounts()

    print("\n========== ALL ACCOUNTS ==========")
    print(f"Total Accounts: {len(accounts)}")

    if not accounts:
        print("No accounts found.")

    for account in accounts:
        print(
            f"{account.get('account_id', 'N/A')} | "
            f"{account.get('customer_id', 'N/A')} | "
            f"{account.get('account_type', 'N/A')} | "
            f"{_money(account.get('balance', 0))} | "
            f"{account.get('status', 'N/A')}"
        )

    print(
        f"Displaying {len(accounts)} of "
        f"{len(accounts)} accounts."
    )


def _display_card(card):
    print("\n========== CARD DETAILS ==========")

    for label, attr in (
        ("Card ID", "card_id"),
        ("Customer ID", "customer_id"),
        ("Account ID", "account_id"),
        ("Card Type", "card_type"),
        ("Card Network", "card_network"),
        ("Issue Date", "issue_date"),
        ("Expiry Date", "expiry_date"),
        ("Credit Limit", "credit_limit"),
        ("Card Status", "status")
    ):
        value = getattr(card, attr, "Not available")

        if attr == "credit_limit":
            value = _money(value)

        print(f"{label}:", value)

    expired = (
        callable(getattr(card, "is_expired", None))
        and card.is_expired()
    )

    status = str(getattr(card, "status", "")).upper()

    if expired:
        message = "Card has expired. Please contact the bank."
    elif status == "ACTIVE":
        message = "Card is active and valid."
    elif status == "INACTIVE":
        message = "Card is inactive. Transactions are not permitted."
    elif status == "BLOCKED":
        message = "Card is blocked. Transactions are not permitted."
    else:
        message = "Card is unavailable."

    print("Message:", message)


def _view_all_cards():
    cards = load_cards()

    print("\n========== ALL CARDS ==========")
    print(f"Total Cards: {len(cards)}")

    if not cards:
        print("No cards found.")

    for card in cards:
        print(
            f"{getattr(card, 'card_id', 'N/A')} | "
            f"{getattr(card, 'customer_id', 'N/A')} | "
            f"{getattr(card, 'account_id', 'N/A')} | "
            f"{getattr(card, 'card_type', 'N/A')} | "
            f"{getattr(card, 'card_network', 'N/A')} | "
            f"{getattr(card, 'status', 'N/A')}"
        )

    print(
        f"Displaying {len(cards)} of "
        f"{len(cards)} cards."
    )


# ============================================================
# CUSTOMER DETAILS
# ============================================================

def customer_details():
    while True:
        print("\n========== CUSTOMER SERVICES ==========")
        print("a. Search Customer by ID")
        print("b. View All Customers")
        print("2. Return to Main Menu")

        choice = input("Enter your choice: ").strip().lower()

        if choice == "a":
            customer_id = input("Enter Customer ID: ").strip()
            customer = get_customer(customer_id)

            if customer:
                _display_customer(customer)
            else:
                print(
                    "\nCustomer not found. "
                    "Please check the Customer ID."
                )

        elif choice == "b":
            _view_all_customers()

        elif choice == "2":
            return

        else:
            print("Invalid choice. Please select a, b or 2.")


# ============================================================
# CUSTOMER ACCOUNT DETAILS
# ============================================================

def customer_account_details():
    while True:
        print("\n========== ACCOUNT SERVICES ==========")
        print("a. Search Account by ID")
        print("b. View All Accounts")
        print("2. Return to Main Menu")

        choice = input("Enter your choice: ").strip().lower()

        if choice == "a":
            account_id = input("Enter Account ID: ").strip().upper()

            account = next(
                (
                    item for item in load_accounts()
                    if item["account_id"].strip().upper() == account_id
                ),
                None
            )

            if account:
                _display_account(account)
            else:
                print(
                    "\nAccount not found. "
                    "Please check the Account ID."
                )

        elif choice == "b":
            _view_all_accounts()

        elif choice == "2":
            return

        else:
            print("Invalid choice. Please select a, b or 2.")


# ============================================================
# CARD DETAILS
# ============================================================

def check_card_details():
    while True:
        print("\n========== CARD SERVICES ==========")
        print("a. Search Card by ID")
        print("b. View All Cards")
        print("2. Return to Main Menu")

        choice = input("Enter your choice: ").strip().lower()

        if choice == "a":
            card_id = input("Enter Card ID: ").strip()

            try:
                card = get_card_details(card_id)
                _display_card(card)

            except (ValueError, KeyError) as error:
                print("Error:", error)

        elif choice == "b":
            _view_all_cards()

        elif choice == "2":
            return

        else:
            print("Invalid choice. Please select a, b or 2.")


# ============================================================
# CHECK ACCOUNT BALANCE
# ============================================================

def check_balance():
    print("\n========== CHECK ACCOUNT BALANCE ==========")

    account_id = input("Enter Account ID: ").strip()

    try:
        balance = get_account_balance(account_id)
        print(f"Available Balance: {_money(balance)}")

    except (ValueError, KeyError) as error:
        print("Error:", error)


# ============================================================
# READ TRANSACTION AMOUNT
# ============================================================

def read_amount():
    try:
        amount = Decimal(input("Enter amount: ").strip())

        if not amount.is_finite() or amount <= 0:
            print("Enter a valid positive amount.")
            return None

        return amount

    except (InvalidOperation, ValueError):
        print("Invalid amount.")
        return None


# ============================================================
# DEPOSIT MONEY
# ============================================================

def deposit_money():
    print("\n========== DEPOSIT MONEY ==========")

    account_id = input("Enter Account ID: ").strip()
    amount = read_amount()

    if amount is None:
        return

    try:
        result = deposit(account_id, amount)

        if result.status == "SUCCESS":
            print("\nDeposit successful!")
            print("Account ID:", account_id)
            print(f"Deposit Amount: {_money(amount)}")
            print(f"Updated Balance: {_money(result.balance)}")

        else:
            print("\nDeposit declined:", result.message)
            print(f"Current Balance: {_money(result.balance)}")

    except (ValueError, KeyError) as error:
        print("Transaction failed:", error)


# ============================================================
# WITHDRAW MONEY
# ============================================================

def withdraw_money():
    print("\n========== WITHDRAW MONEY ==========")

    account_id = input("Enter Account ID: ").strip()

    print("\nSelect Withdrawal Channel:")
    print("1. ATM")
    print("2. ONLINE")
    print("3. MOBILE")
    print("4. BRANCH")

    channels = {
        "1": "ATM",
        "2": "ONLINE",
        "3": "MOBILE",
        "4": "BRANCH"
    }

    channel_choice = input("\nEnter your choice: ").strip()

    if channel_choice not in channels:
        print("Invalid withdrawal channel.")
        return

    channel = channels[channel_choice]
    card_id = None

    if channel == "ATM":
        card_id = input("Enter Card ID: ").strip()

        try:
            card = get_card_details(card_id)

            validate_card(
                card_id,
                card.customer_id,
                account_id
            )

            print("Card validation successful.")

        except (ValueError, KeyError) as error:
            print("\nATM withdrawal denied:", error)
            return

    amount = read_amount()

    if amount is None:
        return

    try:
        result = withdraw(
            account_id,
            amount,
            channel=channel,
            card_id=card_id
        )

        if result.status == "SUCCESS":
            print("\nWithdrawal successful!")
            print("Account ID:", account_id)
            print(f"Withdrawal Amount: {_money(amount)}")
            print("Channel:", channel)
            print(f"Updated Balance: {_money(result.balance)}")

        else:
            print("\nWithdrawal DECLINED!")
            print("Reason:", result.message)
            print(f"Current Balance: {_money(result.balance)}")

    except (ValueError, KeyError) as error:
        print("\nWithdrawal failed:", error)


# ============================================================
# TRANSFER MONEY
# ============================================================

def transfer_money():
    print("\n========== MONEY TRANSFER ==========")

    source = input("Enter Source Account ID: ").strip()
    target = input("Enter Target Account ID: ").strip()

    amount = read_amount()

    if amount is None:
        return

    try:
        result = transfer(source, target, amount)

        if result.status == "SUCCESS":
            print("\nTransfer successful!")
            print("Source Account:", source)
            print("Target Account:", target)
            print(f"Transfer Amount: {_money(amount)}")
            print(f"Source Balance: {_money(result.source_balance)}")
            print(f"Target Balance: {_money(result.target_balance)}")

        else:
            print("\nTransfer DECLINED!")
            print("Reason:", result.message)
            print(f"Source Balance: {_money(result.source_balance)}")
            print(f"Target Balance: {_money(result.target_balance)}")

    except (ValueError, KeyError) as error:
        print("Transfer failed:", error)


# ============================================================
# TRANSACTION HISTORY
# ============================================================

def transaction_history():
    print("\n========== TRANSACTION HISTORY ==========")

    account_id = input("Enter Account ID: ").strip()

    try:
        transactions = get_transactions(account_id)

        if not transactions:
            print("No transactions found.")
            return

        for transaction in transactions:
            print("--------------------------------------")
            print("Transaction ID:", transaction["transaction_id"])
            print("Type:", transaction["transaction_type"])
            print("Amount:", _money(transaction["amount"]))
            print("Channel:", transaction["channel"])
            print("Status:", transaction["status"])
            print("Date:", transaction["transaction_timestamp"])

    except (ValueError, KeyError) as error:
        print("Error:", error)


# ============================================================
# GENERATE MONTHLY ACCOUNT STATEMENT
# ============================================================


def generate_monthly_statement():
    from calendar import month_name

    print("\n========== MONTHLY ACCOUNT STATEMENT ==========")

    account_id = input("Enter Account ID: ").strip()

    try:
        year = int(input("Enter Year (YYYY): ").strip())
        month = int(input("Enter Month (1-12): ").strip())

        if year < 1 or month < 1 or month > 12:
            raise ValueError("Enter a valid year and month.")

        statement = monthly_statement(account_id, year, month)
        pdf_path = export_statement_pdf(statement)

        statement_period = f"{month_name[month]} {year}"

        print("\n========== STATEMENT GENERATED SUCCESSFULLY ==========")
        print(f"Account ID       : {account_id}")
        print(f"Statement Period : {statement_period}")
        print(f"Format           : PDF")
        print(f"Statement Year   : {year}")
        print(f"Statement Month  : {month}")
        print(f"PDF Location     : {pdf_path}")
        print("Your monthly statement is ready.")
        print("=" * 55)

    except (ValueError, KeyError) as error:
        print("\nStatement generation failed:", error)

    except OSError as error:
        print("\nUnable to save the statement:", error)

    except Exception as error:
        print("\nUnexpected error while generating statement:", error)


# ============================================================
# CHECK DAILY ATM WITHDRAWAL LIMIT
# ============================================================

def check_daily_withdrawal_limit():
    print("\n========== DAILY ATM WITHDRAWAL LIMIT ==========")

    account_id = input("Enter Account ID: ").strip()
    card_id = input("Enter Card ID: ").strip()

    try:
        card = get_card_details(card_id)

        validate_card(
            card_id,
            card.customer_id,
            account_id
        )

        result = get_daily_withdrawal_limit(account_id)

        print("\n========== ATM WITHDRAWAL SUMMARY ==========")

        print(
            "Daily ATM Withdrawal Limit:",
            _money(result["daily_limit"])
        )

        print(
            "Today's ATM Withdrawals:",
            _money(result["used_limit"])
        )

        print(
            "Remaining ATM Withdrawal Limit:",
            _money(result["remaining_limit"])
        )

    except (ValueError, KeyError) as error:
        print("Unable to retrieve ATM limit:", error)


# ============================================================
# VIEW TRANSACTION STATUS
# ============================================================

def view_transaction_status():
    print("\n========== VIEW TRANSACTION STATUS ==========")

    transaction_id = input("Enter Transaction ID: ").strip()
    transactions = load_transactions()

    transaction = next(
        (
            txn for txn in transactions
            if txn["transaction_id"].strip().upper()
            == transaction_id.upper()
        ),
        None
    )

    if transaction is None:
        print("\nTransaction not found. Please check the Transaction ID.")
        return

    print("\n========== TRANSACTION DETAILS ==========")
    print(f"Transaction ID : {transaction['transaction_id']}")
    print(f"Account ID     : {transaction['account_id']}")
    print(f"Type           : {transaction['transaction_type']}")
    print(f"Amount         : {_money(transaction['amount'])}")
    print(f"Channel        : {transaction['channel']}")
    print(f"Date           : {transaction['transaction_timestamp']}")
    print(f"Status         : {transaction['status']}")
    print("=========================================")


# ============================================================
# FLAG TRANSACTION FOR REVIEW
# ============================================================

def flag_transaction_for_review():
    print("\n========== FLAG TRANSACTION FOR REVIEW ==========")

    transaction_id = input("Enter Transaction ID: ").strip()
    transactions = load_transactions()

    transaction = next(
        (
            txn for txn in transactions
            if txn["transaction_id"].strip().upper()
            == transaction_id.upper()
        ),
        None
    )

    if transaction is None:
        print("\nTransaction not found. Please check the Transaction ID.")
        return

    amount = transaction["amount"]
    requires_review = flag_for_review(amount)

    print("\n========== TRANSACTION REVIEW ==========")
    print(f"Transaction ID : {transaction['transaction_id']}")
    print(f"Account ID     : {transaction['account_id']}")
    print(f"Amount         : {_money(amount)}")

    if requires_review:
        print("Review Status  : REVIEW REQUIRED")
        print("Reason         : Transaction amount exceeds $10,000.")
    else:
        print("Review Status  : NO REVIEW REQUIRED")
        print("Reason         : Transaction amount is within the threshold.")

    print("========================================")


# ============================================================
# CONTINUE OR EXIT
# ============================================================

def continue_or_exit():
    while True:
        print("\n----------------------------------------")
        print("1. Return to Main Menu")
        print("2. Exit SmartBank Assist")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            return True

        elif choice == "2":
            print("\nThank you for using SmartBank Assist!")
            print("Have a great day!")
            return False

        else:
            print("Invalid choice. Please enter 1 or 2.")


# ============================================================
# MAIN MENU
# ============================================================

def display_menu():
    print("\n" + "=" * 48)
    print("           WELCOME TO SMARTBANK ASSIST")
    print("=" * 48)

    print("\nHello! Welcome to SmartBank Banking.")
    print("\nHow can I help you today?")

    print("\n---------------- CUSTOMER SERVICES --------------")
    print("1. Customer Details")
    print("2. Customer Account Details")
    print("3. Check Account Balance")
    print("4. Check Card Details")

    print("\n---------------- BANKING SERVICES ---------------")
    print("5. Deposit Money")
    print("6. Withdraw Money (ATM requires Card ID)")
    print("7. Transfer Money")
    print("8. View Transaction History")
    print("9. Generate Monthly Account Statement")

    print("\n---------------- ADDITIONAL SERVICES -------------")
    print("10. Check Daily ATM Withdrawal Limit (Card ID required)")
    print("11. View Transaction Status")
    print("12. Flag Transaction for Review")

    print("\n13. Exit")
    print("=" * 48)


# ============================================================
# MAIN APPLICATION
# ============================================================

def main():
    operations = {
        "1": customer_details,
        "2": customer_account_details,
        "3": check_balance,
        "4": check_card_details,
        "5": deposit_money,
        "6": withdraw_money,
        "7": transfer_money,
        "8": transaction_history,
        "9": generate_monthly_statement,
        "10": check_daily_withdrawal_limit,
        "11": view_transaction_status,
        "12": flag_transaction_for_review
    }

    while True:
        display_menu()

        choice = input("Enter your choice: ").strip()

        if choice == "13":
            print("\nThank you for using SmartBank Assist!")
            print("Have a great day!")
            break

        elif choice in operations:
            operations[choice]()

        else:
            print("\nInvalid choice. Please select a number from 1 to 13.")
            continue

        if not continue_or_exit():
            break


if __name__ == "__main__":
    main()
