from datetime import date

from src.customers.customer import Customer


def test_create_customer():
    customer = Customer(
        customer_id="CUST001",
        first_name="John",
        last_name="Smith",
        state="California",
        customer_since=date(2024, 1, 15),
        risk_category="LOW"
    )

    assert customer.customer_id == "CUST001"
    assert customer.get_full_name() == "John Smith"


def test_customer_details():
    customer = Customer(
        customer_id="CUST002",
        first_name="Emma",
        last_name="Johnson",
        state="Texas",
        customer_since=date(2023, 6, 20),
        risk_category="MEDIUM"
    )

    assert customer.state == "Texas"
    assert customer.risk_category == "MEDIUM"
