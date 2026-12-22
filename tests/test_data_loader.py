from src.utils.data_loader import (
    load_customers,
    load_accounts,
    load_transactions
)


def test_load_customers():
    customers = load_customers()
    assert len(customers) > 0


def test_load_accounts():
    accounts = load_accounts()
    assert len(accounts) > 0


def test_load_transactions():
    transactions = load_transactions()
    assert len(transactions) > 0
