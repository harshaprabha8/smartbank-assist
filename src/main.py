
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

from src.utils.data_loader import load_accounts, load_transactions


# ==================================================
# CUSTOMER DETAILS
# ==================================================

def customer_details():
    print("\n========== CUSTOMER DETAILS ==========")

    customer_id = input("Enter Customer ID: ").strip()
    customer = get_customer(customer_id)

    if customer:
        print("\n========== CUSTOMER DETAILS ==========")
        print("Customer Name:", customer["first_name"], customer["last_name"])
        print("Customer ID:", customer["customer_id"])
        print("State:", customer.get("state", "Not available"))
        print("Customer Since:", customer.get("customer_since", "Not available"))
        print("Risk Category:", customer.get("risk_category", "Not available"))
    else:
        print("\nCustomer not found. Please check the Customer ID.")


def customer_account_details():
    print("\n========== CUSTOMER ACCOUNT DETAILS ==========")

    account_id = input("Enter Account ID: ").strip()
    accounts = load_accounts()

    account = next(
        (
            item for item in accounts
            if item["account_id"].strip() == account_id
        ),
        None
    )

    if not account:
        print("\nAccount not found. Please check the Account ID.")
        return

    print("\n========== ACCOUNT DETAILS ==========")
    print("Account ID:", account["account_id"])
    print("Customer ID:", account["customer_id"])
    print("Account Type:", account["account_type"])
    print("Balance:", account["balance"])
    print("Status:", account["status"])
    print("Opened Date:", account["opened_date"])


# ==================================================
# BALANCE AND CARD DETAILS
# ==================================================

def check_balance():
    print("\n========== CHECK ACCOUNT BALANCE ==========")

    account_id = input("Enter Account ID: ").strip()

    try:
        balance = get_account_balance(account_id)
        print(f"Available Balance: {balance:.2f}")

    except (ValueError, KeyError) as error:
        print("Error:", error)


def check_card_details():
    print("\n========== CHECK CARD DETAILS ==========")

    card_id = input("Enter Card ID: ").strip()

    try:
        card = get_card_details(card_id)

        print("\n========== CARD INFORMATION ==========")
        print("Card ID:", card.card_id)
        print("Customer ID:", card.customer_id)
        print("Account ID:", card.account_id)
        print("Card Type:", card.card_type)
        print("Card Network:", card.card_network)
        print("Issue Date:", card.issue_date)
        print("Expiry Date:", card.expiry_date)
        print("Credit Limit:", f"{card.credit_limit:.2f}")
        print("Card Status:", card.status)

        if card.is_expired():
            print("Message: Card has expired. Please contact the bank.")

        elif card.status == "ACTIVE":
            print("Message: Card is active and valid.")

        elif card.status == "INACTIVE":
            print("Message: Card is inactive. Transactions are not permitted.")

        elif card.status == "BLOCKED":
            print("Message: Card is blocked. Transactions are not permitted.")

        else:
            print("Message: Card is unavailable.")

    except (ValueError, KeyError) as error:
        print("Error:", error)


# ==================================================
# AMOUNT INPUT
# ==================================================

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


# ==================================================
# DEPOSIT
# ==================================================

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
            print(f"Deposit Amount: {amount:.2f}")
            print(f"Updated Balance: {result.balance:.2f}")
        else:
            print("\nDeposit declined:", result.message)
            print(f"Current Balance: {result.balance:.2f}")

    except (ValueError, KeyError) as error:
        print("Transaction failed:", error)


# ==================================================
# WITHDRAWAL
# ==================================================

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
            print(f"Withdrawal Amount: {amount:.2f}")
            print("Channel:", channel)
            print(f"Updated Balance: {result.balance:.2f}")

        else:
            print("\nWithdrawal DECLINED!")
            print("Reason:", result.message)
            print(f"Current Balance: {result.balance:.2f}")

    except (ValueError, KeyError) as error:
        print("\nWithdrawal failed:", error)


# ==================================================
# MONEY TRANSFER
# ==================================================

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
            print(f"Transfer Amount: {amount:.2f}")
            print(f"Source Balance: {result.source_balance:.2f}")
            print(f"Target Balance: {result.target_balance:.2f}")

        else:
            print("\nTransfer DECLINED!")
            print("Reason:", result.message)
            print(f"Source Balance: {result.source_balance:.2f}")
            print(f"Target Balance: {result.target_balance:.2f}")

    except (ValueError, KeyError) as error:
        print("Transfer failed:", error)


# ==================================================
# TRANSACTION HISTORY
# ==================================================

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
            print("Amount:", transaction["amount"])
            print("Channel:", transaction["channel"])
            print("Status:", transaction["status"])
            print("Date:", transaction["transaction_timestamp"])

    except (ValueError, KeyError) as error:
        print("Error:", error)


# ==================================================
# MONTHLY STATEMENT
# ==================================================

def generate_monthly_statement():
    print("\n========== MONTHLY ACCOUNT STATEMENT ==========")

    account_id = input("Enter Account ID: ").strip()

    try:
        year = int(input("Enter Year (YYYY): ").strip())
        month = int(input("Enter Month (1-12): ").strip())

        statement = monthly_statement(account_id, year, month)

        print("\n========== ACCOUNT STATEMENT ==========")
        print("Account ID:", statement["account_id"])
        print(
            "Statement Month:",
            f"{statement['month']:02d}/{statement['year']}"
        )

        print(
            "\nOpening Balance:",
            f"{statement['opening_balance']:.2f}"
        )

        print("\nTRANSACTION DETAILS")
        print("--------------------------------------")

        if statement["transactions"]:
            for transaction in statement["transactions"]:
                print("Transaction ID:", transaction["transaction_id"])
                print("Date:", transaction["transaction_timestamp"])
                print("Type:", transaction["transaction_type"])
                print("Amount:", transaction["amount"])
                print("Channel:", transaction["channel"])
                print("Status:", transaction["status"])
                print("--------------------------------------")
        else:
            print("No transactions found for this month.")

        print(
            "\nTotal Deposits:",
            f"{statement['total_deposits']:.2f}"
        )

        print(
            "Total Withdrawals:",
            f"{statement['total_withdrawals']:.2f}"
        )

        print(
            "Closing Balance:",
            f"{statement['closing_balance']:.2f}"
        )

    except (ValueError, KeyError) as error:
        print("\nStatement generation failed:", error)


# ==================================================
# DAILY ATM WITHDRAWAL LIMIT
# ==================================================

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
            f"{result['daily_limit']:.2f}"
        )

        print(
            "Today's ATM Withdrawals:",
            f"{result['used_limit']:.2f}"
        )

        print(
            "Remaining ATM Withdrawal Limit:",
            f"{result['remaining_limit']:.2f}"
        )

    except (ValueError, KeyError) as error:
        print("Unable to retrieve ATM limit:", error)


# ==================================================
# TRANSACTION STATUS
# ==================================================

def view_transaction_status():
    print("\n========== VIEW TRANSACTION STATUS ==========")

    transaction_id = input("Enter Transaction ID: ").strip()
    transactions = load_transactions()

    transaction = next(
        (
            txn for txn in transactions
            if txn["transaction_id"].strip().upper() == transaction_id.upper()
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
    print(f"Amount         : {transaction['amount']}")
    print(f"Channel        : {transaction['channel']}")
    print(f"Date           : {transaction['transaction_timestamp']}")
    print(f"Status         : {transaction['status']}")
    print("=========================================")


# ==================================================
# FLAG TRANSACTION FOR REVIEW
# ==================================================

def flag_transaction_for_review():
    print("\n========== FLAG TRANSACTION FOR REVIEW ==========")

    transaction_id = input("Enter Transaction ID: ").strip()
    transactions = load_transactions()

    transaction = next(
        (
            txn for txn in transactions
            if txn["transaction_id"].strip().upper() == transaction_id.upper()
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
    print(f"Amount         : ₹{amount}")

    if requires_review:
        print("Review Status  : REVIEW REQUIRED")
        print("Reason         : Transaction amount exceeds ₹10,000.")
    else:
        print("Review Status  : NO REVIEW REQUIRED")
        print("Reason         : Transaction amount is within the threshold.")

    print("========================================")


# ==================================================
# MENU CONTROL
# ==================================================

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


# ==================================================
# MAIN APPLICATION
# ==================================================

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
