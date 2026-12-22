from datetime import date
from decimal import Decimal

from src.accounts.account import Account


def test_create_account():
    account = Account(
        account_id="ACC001",
        customer_id="CUST001",
        account_type="SAVINGS",
        balance=Decimal("5000.00"),
        status="ACTIVE",
        opened_date=date(2024, 1, 15)
    )

    assert account.account_id == "ACC001"
    assert account.get_balance() == Decimal("5000.00")


def test_inactive_account():
    account = Account(
        account_id="ACC002",
        customer_id="CUST001",
        account_type="CHECKING",
        balance=Decimal("3000.00"),
        status="INACTIVE",
        opened_date=date(2024, 2, 10)
    )

    assert account.is_active() is False
