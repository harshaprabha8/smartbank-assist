from datetime import datetime
from decimal import Decimal

from src.transactions.transaction import Transaction


def test_create_transaction():
    transaction = Transaction(
        transaction_id="TXN001",
        account_id="ACC001",
        transaction_timestamp=datetime(2026, 12, 21, 10, 30),
        transaction_type="DEPOSIT",
        amount=Decimal("1000.00"),
        merchant_category="BANKING",
        channel="ONLINE",
        location="California",
        status="SUCCESS"
    )

    assert transaction.transaction_id == "TXN001"
    assert transaction.amount == Decimal("1000.00")


def test_transaction_details():
    transaction = Transaction(
        transaction_id="TXN002",
        account_id="ACC001",
        transaction_timestamp=datetime(2026, 12, 21, 11, 0),
        transaction_type="WITHDRAWAL",
        amount=Decimal("500.00"),
        merchant_category="CASH",
        channel="ATM",
        location="California",
        status="SUCCESS"
    )

    assert isinstance(transaction.transaction_timestamp, datetime)
    assert transaction.transaction_type == "WITHDRAWAL"
