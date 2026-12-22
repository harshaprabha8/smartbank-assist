from datetime import date, timedelta
from decimal import Decimal

from src.cards.card import Card


def test_create_card():
    card = Card(
        card_id="CARD001",
        customer_id="CUST001",
        account_id="ACC001",
        card_type="DEBIT",
        status="ACTIVE",
        credit_limit=Decimal("0.00")
    )

    assert card.card_id == "CARD001"
    assert card.is_active() is True


def test_card_validity():
    card = Card(
        card_id="CARD002",
        customer_id="CUST001",
        account_id="ACC001",
        card_type="DEBIT",
        status="ACTIVE",
        credit_limit=Decimal("0.00"),
        expiry_date=date.today() + timedelta(days=365)
    )

    assert card.is_valid() is True


def test_activate_card():
    card = Card(
        card_id="CARD003",
        customer_id="CUST001",
        account_id="ACC001",
        card_type="DEBIT",
        status="INACTIVE",
        credit_limit=Decimal("0.00")
    )

    card.activate()

    assert card.status == "ACTIVE"
