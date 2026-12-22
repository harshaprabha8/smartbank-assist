import pytest
from decimal import Decimal

from src.utils.banking_service import (
    flag_for_review,
    calculate_overdraft_fee,
    _validate_amount
)


def test_flag_large_transaction():
    assert flag_for_review(12000) is True


def test_normal_transaction():
    assert flag_for_review(5000) is False


def test_valid_transaction_amount():
    amount = _validate_amount(1000)
    assert amount == Decimal("1000.00")


def test_invalid_transaction_amount():
    with pytest.raises(ValueError):
        _validate_amount(-100)


def test_checking_overdraft_fee():
    fee = calculate_overdraft_fee(
        "CHECKING",
        -100,
        500,
        25
    )
    assert fee == Decimal("25")
