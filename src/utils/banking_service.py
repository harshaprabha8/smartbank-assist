
import csv
import uuid

from dataclasses import dataclass
from datetime import datetime, date
from decimal import Decimal, InvalidOperation

from src.cards.card import Card

from src.utils.data_loader import (
    DATA_DIR,
    load_customers,
    load_accounts,
    load_transactions
)


@dataclass
class TransactionResult:
    status: str
    message: str
    balance: Decimal = Decimal("0.00")
    source_balance: Decimal = Decimal("0.00")
    target_balance: Decimal = Decimal("0.00")

def load_cards():
    file_path = DATA_DIR / "cards.csv"
    cards = []

    with open(file_path, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        for row in reader:
            card = Card(
                card_id=row["card_id"],
                customer_id=row["customer_id"],
                account_id=row["account_id"],
                card_type=row["card_type"],
                status=row["status"],
                credit_limit=Decimal(row["credit_limit"]),
                card_network=row["card_network"],
                issue_date=date.fromisoformat(row["issue_date"]),
                expiry_date=date.fromisoformat(row["expiry_date"])
            )
            cards.append(card)

    return cards


def get_cards_by_customer(customer_id):
    customer = get_customer(customer_id)

    if customer is None:
        raise ValueError("Customer not found")

    return [
        card for card in load_cards()
        if card.customer_id == customer_id
    ]


def get_cards_by_account(account_id):
    _find_account(account_id, load_accounts())

    return [
        card for card in load_cards()
        if card.account_id == account_id
    ]


def get_card_details(card_id):
    for card in load_cards():
        if card.card_id == card_id:
            return card

    raise ValueError("Card not found")


def validate_card(card_id, customer_id, account_id):
    card = get_card_details(card_id)

    if card.customer_id != customer_id:
        raise ValueError("Card does not belong to this customer")

    if card.account_id != account_id:
        raise ValueError("Card is not linked to this account")

    if card.is_expired():
        raise ValueError("Card has expired")

    if card.status == "BLOCKED":
        raise ValueError("Card is blocked. ATM transaction denied.")

    if card.status == "INACTIVE":
        raise ValueError("Card is inactive. ATM transaction denied.")

    if card.status != "ACTIVE":
        raise ValueError("Card is not active")

    return True

def get_customer(customer_id):
    for customer in load_customers():
        if customer["customer_id"] == customer_id:
            return customer

    return None


def get_accounts(customer_id):
    return [
        account for account in load_accounts()
        if account["customer_id"] == customer_id
    ]


def get_account_balance(account_id):
    accounts = load_accounts()

    for account in accounts:
        if account["account_id"] == account_id:
            return Decimal(account["balance"])

    raise ValueError("Account not found")


def get_transactions(account_id):
    return [
        transaction for transaction in load_transactions()
        if transaction["account_id"] == account_id
    ]

def _validate_amount(amount):
    try:
        value = Decimal(str(amount)).quantize(Decimal("0.01"))

    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Invalid transaction amount")

    if not value.is_finite() or value <= 0:
        raise ValueError("Amount must be greater than zero")

    return value


def _find_account(account_id, accounts):
    for account in accounts:
        if account["account_id"] == account_id:
            return account

    raise ValueError("Account not found")


def _save_accounts(accounts):
    file_path = DATA_DIR / "accounts.csv"

    fieldnames = [
        "account_id",
        "customer_id",
        "account_type",
        "balance",
        "status",
        "opened_date"
    ]

    with open(
        file_path,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(accounts)

def _record_transaction(account_id, transaction_type, amount, channel):
    file_path = DATA_DIR / "transactions.csv"

    transaction = {
        "transaction_id": "TXN" + uuid.uuid4().hex[:10].upper(),
        "account_id": account_id,
        "transaction_timestamp": datetime.now().isoformat(
            timespec="seconds"
        ),
        "transaction_type": transaction_type,
        "amount": str(amount),
        "merchant_category": "BANKING",
        "channel": channel,
        "location": "SYNTHETIC",
        "status": "SUCCESS"
    }

    if not file_path.exists() or file_path.stat().st_size == 0:
        with open(
            file_path,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=list(transaction.keys())
            )
            writer.writeheader()
            writer.writerow(transaction)

        return

    with open(file_path, "rb+") as check_file:
        check_file.seek(-1, 2)
        last_character = check_file.read(1)

        if last_character not in (b"\n", b"\r"):
            check_file.seek(0, 2)
            check_file.write(b"\n")

    with open(
        file_path,
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(transaction.keys())
        )
        writer.writerow(transaction)

def deposit(account_id, amount):
    amount = _validate_amount(amount)

    accounts = load_accounts()
    account = _find_account(account_id, accounts)

    current_balance = Decimal(account["balance"])

    if account["status"] != "ACTIVE":
        return TransactionResult(
            status="DECLINED",
            message="Account is not active",
            balance=current_balance
        )

    new_balance = current_balance + amount
    account["balance"] = str(new_balance)

    _save_accounts(accounts)

    _record_transaction(
        account_id,
        "DEPOSIT",
        amount,
        "ONLINE"
    )

    return TransactionResult(
        status="SUCCESS",
        message="Deposit successful",
        balance=new_balance
    )

def withdraw(account_id, amount, channel="ATM", card_id=None):
    amount = _validate_amount(amount)

    channel = channel.strip().upper()

    allowed_channels = {
        "ATM",
        "ONLINE",
        "MOBILE",
        "BRANCH"
    }

    if channel not in allowed_channels:
        raise ValueError("Invalid withdrawal channel")

    accounts = load_accounts()
    account = _find_account(account_id, accounts)

    current_balance = Decimal(account["balance"])

    if account["status"] != "ACTIVE":
        return TransactionResult(
            status="DECLINED",
            message="Account is not active",
            balance=current_balance
        )

    if channel == "ATM":

        if not card_id:
            raise ValueError(
                "Card ID is required for ATM withdrawals"
            )

        card = get_card_details(card_id)

        validate_card(
            card_id,
            card.customer_id,
            account_id
        )

    if amount > current_balance:
        return TransactionResult(
            status="DECLINED",
            message="Insufficient funds",
            balance=current_balance
        )

    if channel == "ATM":

        today_total = Decimal("0.00")
        transactions = load_transactions()

        for transaction in transactions:

            if (
                transaction["account_id"] == account_id
                and transaction["transaction_type"] == "WITHDRAWAL"
                and transaction["channel"] == "ATM"
                and transaction["status"] == "SUCCESS"
            ):

                transaction_date = datetime.fromisoformat(
                    transaction["transaction_timestamp"]
                ).date()

                if transaction_date == date.today():
                    today_total += Decimal(transaction["amount"])

        if today_total + amount > Decimal("2500.00"):
            return TransactionResult(
                status="DECLINED",
                message="Daily ATM withdrawal limit exceeded",
                balance=current_balance
            )

    new_balance = current_balance - amount
    account["balance"] = str(new_balance)

    _save_accounts(accounts)

    _record_transaction(
        account_id,
        "WITHDRAWAL",
        amount,
        channel
    )

    return TransactionResult(
        status="SUCCESS",
        message="Withdrawal successful",
        balance=new_balance
    )

def transfer(source_account, target_account, amount):
    amount = _validate_amount(amount)

    if source_account == target_account:
        raise ValueError(
            "Source and target accounts must differ"
        )

    accounts = load_accounts()

    source = _find_account(source_account, accounts)
    target = _find_account(target_account, accounts)

    source_balance = Decimal(source["balance"])
    target_balance = Decimal(target["balance"])

    if (
        source["status"] != "ACTIVE"
        or target["status"] != "ACTIVE"
    ):
        return TransactionResult(
            status="DECLINED",
            message="Both accounts must be active",
            source_balance=source_balance,
            target_balance=target_balance
        )

    if amount > source_balance:
        return TransactionResult(
            status="DECLINED",
            message="Insufficient funds",
            source_balance=source_balance,
            target_balance=target_balance
        )

    new_source_balance = source_balance - amount
    new_target_balance = target_balance + amount

    source["balance"] = str(new_source_balance)
    target["balance"] = str(new_target_balance)

    _save_accounts(accounts)

    _record_transaction(
        source_account,
        "TRANSFER_OUT",
        amount,
        "ONLINE"
    )

    _record_transaction(
        target_account,
        "TRANSFER_IN",
        amount,
        "ONLINE"
    )

    return TransactionResult(
        status="SUCCESS",
        message="Transfer successful",
        source_balance=new_source_balance,
        target_balance=new_target_balance
    )

def flag_for_review(transaction_amount):
    amount = _validate_amount(transaction_amount)

    return amount > Decimal("10000.00")

def monthly_statement(account_id, year, month):

    if not 1 <= month <= 12:
        raise ValueError("Invalid month")

    if year < 1:
        raise ValueError("Invalid year")

    account = _find_account(account_id, load_accounts())
    transactions = get_transactions(account_id)

    monthly_transactions = []

    total_deposits = Decimal("0.00")
    total_withdrawals = Decimal("0.00")

    for transaction in transactions:

        transaction_date = datetime.fromisoformat(
            transaction["transaction_timestamp"]
        )

        if (
            transaction_date.year == year
            and transaction_date.month == month
            and transaction["status"] == "SUCCESS"
        ):

            monthly_transactions.append(transaction)

            amount = Decimal(transaction["amount"])

            if transaction["transaction_type"] in (
                "DEPOSIT",
                "TRANSFER_IN"
            ):
                total_deposits += amount

            elif transaction["transaction_type"] in (
                "WITHDRAWAL",
                "TRANSFER_OUT"
            ):
                total_withdrawals += amount

    current_balance = Decimal(account["balance"])

    opening_balance = (
        current_balance - total_deposits + total_withdrawals
    )

    return {
        "account_id": account_id,
        "year": year,
        "month": month,
        "opening_balance": opening_balance,
        "transactions": monthly_transactions,
        "total_deposits": total_deposits,
        "total_withdrawals": total_withdrawals,
        "closing_balance": current_balance
    }

def calculate_overdraft_fee(
    account_type,
    balance,
    overdraft_limit,
    fee
):
    balance = Decimal(str(balance))
    overdraft_limit = Decimal(str(overdraft_limit))
    fee = Decimal(str(fee))

    if not all(
        value.is_finite()
        for value in (balance, overdraft_limit, fee)
    ):
        raise ValueError("Invalid overdraft value")

    if account_type != "CHECKING":
        raise ValueError(
            "Overdraft is only available for Checking accounts"
        )

    if overdraft_limit < 0 or fee < 0:
        raise ValueError(
            "Overdraft limit and fee cannot be negative"
        )

    if balance >= 0:
        return Decimal("0.00")

    if balance < -overdraft_limit:
        raise ValueError("Overdraft limit exceeded")

    return fee

def get_daily_withdrawal_limit(account_id):
    _find_account(account_id, load_accounts())

    daily_limit = Decimal("2500.00")
    today_total = Decimal("0.00")

    transactions = get_transactions(account_id)

    for transaction in transactions:

        if (
            transaction["transaction_type"] == "WITHDRAWAL"
            and transaction["channel"] == "ATM"
            and transaction["status"] == "SUCCESS"
        ):

            transaction_date = datetime.fromisoformat(
                transaction["transaction_timestamp"]
            ).date()

            if transaction_date == date.today():
                today_total += Decimal(transaction["amount"])

    remaining_limit = max(
        Decimal("0.00"),
        daily_limit - today_total
    )

    return {
        "daily_limit": daily_limit,
        "used_limit": today_total,
        "remaining_limit": remaining_limit
    }
