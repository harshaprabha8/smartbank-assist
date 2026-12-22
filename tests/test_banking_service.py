import shutil
import pytest
from decimal import Decimal
from pathlib import Path

from src.utils import banking_service, data_loader


@pytest.fixture
def test_data(tmp_path, monkeypatch):
    # Locate permanent testing CSV files
    source = Path(__file__).resolve().parent / "test_data"

    # Copy testing CSV files to temporary directory
    for filename in [
        "customers.csv",
        "accounts.csv",
        "transactions.csv",
        "cards.csv"
    ]:
        shutil.copy(source / filename, tmp_path / filename)

    # Redirect modules to temporary test data
    monkeypatch.setattr(data_loader, "DATA_DIR", tmp_path)
    monkeypatch.setattr(banking_service, "DATA_DIR", tmp_path)


def test_get_customer(test_data):
    customer = banking_service.get_customer("CUST001")

    assert customer is not None
    assert customer["first_name"] == "John"


def test_get_accounts(test_data):
    accounts = banking_service.get_accounts("CUST001")

    assert len(accounts) == 2


def test_get_account_balance(test_data):
    balance = banking_service.get_account_balance("ACC001")

    assert isinstance(balance, Decimal)
    assert balance == Decimal("4500.00")


def test_get_transactions(test_data):
    transactions = banking_service.get_transactions("ACC001")

    assert len(transactions) == 2


def test_get_card_details(test_data):
    card = banking_service.get_card_details("CARD001")

    assert card.card_id == "CARD001"
    assert card.status == "ACTIVE"


def test_flag_large_transaction(test_data):
    assert banking_service.flag_for_review(15000) is True
