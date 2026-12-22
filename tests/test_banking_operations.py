import shutil
import pytest

from pathlib import Path
from src.utils import banking_service, data_loader


@pytest.fixture
def test_data(tmp_path, monkeypatch):
    # Locate the permanent test CSV folder
    source = Path(__file__).resolve().parent / "test_data"

    # Copy test CSV files into a temporary directory
    for filename in [
        "customers.csv",
        "accounts.csv",
        "transactions.csv",
        "cards.csv"
    ]:
        shutil.copy(source / filename, tmp_path / filename)

    # Redirect banking modules to temporary test data
    monkeypatch.setattr(data_loader, "DATA_DIR", tmp_path)
    monkeypatch.setattr(banking_service, "DATA_DIR", tmp_path)


def test_deposit(test_data):
    result = banking_service.deposit("ACC001", 1000)

    assert result.status == "SUCCESS"
    assert result.balance == 5500


def test_withdraw(test_data):
    result = banking_service.withdraw(
        "ACC001", 500, channel="ATM", card_id="CARD001"
    )

    assert result.status == "SUCCESS"
    assert result.balance == 4000


def test_insufficient_balance(test_data):
    result = banking_service.withdraw(
        "ACC001", 10000, channel="ATM", card_id="CARD001"
    )

    assert result.status == "DECLINED"
    assert result.message == "Insufficient funds"
    assert result.balance == 4500


def test_transfer(test_data):
    result = banking_service.transfer("ACC001", "ACC002", 1000)

    assert result.status == "SUCCESS"
    assert result.source_balance == 3500
    assert result.target_balance == 4000


def test_invalid_account_deposit(test_data):
    with pytest.raises(ValueError, match="Account not found"):
        banking_service.deposit("INVALID001", 100)


def test_negative_transaction_amount(test_data):
    with pytest.raises(ValueError):
        banking_service.deposit("ACC001", -500)


def test_inactive_account_deposit(test_data):
    result = banking_service.deposit("ACC005", 1000)

    assert result.status == "DECLINED"
    assert result.message == "Account is not active"
    assert result.balance == 12000