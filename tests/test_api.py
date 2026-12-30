from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to SmartBank Assist API",
        "status": "Running"
    }


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy"
    }

    # CUSTOMER API TESTS

def test_get_all_customers():
    response = client.get("/customers/")

    assert response.status_code == 200

    data = response.json()

    assert data["total_customers"] >= 5
    assert len(data["customers"]) >= 1


def test_get_customer_by_id():
    response = client.get("/customers/CUST001")

    assert response.status_code == 200

    data = response.json()

    assert data["customer_id"] == "CUST001"
    assert data["first_name"] == "John"


def test_get_invalid_customer():
    response = client.get("/customers/INVALID001")

    assert response.status_code == 404
    assert response.json()["detail"] == "Customer not found"


def test_get_customer_accounts():
    response = client.get("/customers/CUST001/accounts")

    assert response.status_code == 200

    data = response.json()

    assert data["customer_id"] == "CUST001"
    assert data["total_accounts"] >= 1


def test_get_customer_cards():
    response = client.get("/customers/CUST001/cards")

    assert response.status_code == 200

    data = response.json()

    assert data["customer_id"] == "CUST001"
    assert data["total_cards"] >= 1


def test_customer_pagination():
    response = client.get("/customers/?limit=2&offset=0")

    assert response.status_code == 200

    data = response.json()

    assert data["limit"] == 2
    assert data["offset"] == 0
    assert len(data["customers"]) <= 2

# ACCOUNT API TESTS

def test_get_all_accounts():
    response = client.get("/accounts/")

    assert response.status_code == 200

    data = response.json()

    assert data["total_accounts"] >= 1
    assert len(data["accounts"]) >= 1


def test_get_account_by_id():
    response = client.get("/accounts/ACC001")

    assert response.status_code == 200

    data = response.json()

    assert data["account_id"] == "ACC001"
    assert data["customer_id"] == "CUST001"


def test_get_invalid_account():
    response = client.get("/accounts/INVALID001")

    assert response.status_code == 404
    assert response.json()["detail"] == "Account not found"


def test_get_account_balance():
    response = client.get("/accounts/ACC001/balance")

    assert response.status_code == 200

    data = response.json()

    assert data["account_id"] == "ACC001"
    assert "balance" in data


def test_get_account_transactions():
    response = client.get("/accounts/ACC001/transactions")

    assert response.status_code == 200

    data = response.json()

    assert data["account_id"] == "ACC001"
    assert data["total_transactions"] >= 0


def test_invalid_account_transactions():
    response = client.get("/accounts/INVALID001/transactions")

    assert response.status_code == 404
    assert response.json()["detail"] == "Account not found"


def test_account_pagination():
    response = client.get("/accounts/?limit=2&offset=0")

    assert response.status_code == 200

    data = response.json()

    assert data["limit"] == 2
    assert data["offset"] == 0
    assert len(data["accounts"]) <= 2


# ==================================================
# CARD API TESTS
# ==================================================

def test_get_all_cards():
    response = client.get("/cards/")

    assert response.status_code == 200

    data = response.json()

    assert data["total_cards"] >= 1
    assert len(data["cards"]) >= 1


def test_get_card_by_id():
    response = client.get("/cards/CARD001")

    assert response.status_code == 200

    data = response.json()

    assert data["card_id"] == "CARD001"
    assert data["customer_id"] == "CUST001"


def test_get_invalid_card():
    response = client.get("/cards/INVALID001")

    assert response.status_code == 404
    assert response.json()["detail"] == "Card not found"


def test_get_card_daily_limit():
    response = client.get("/cards/CARD001/daily-limit")

    assert response.status_code == 200

    data = response.json()

    assert data["card_id"] == "CARD001"
    assert data["daily_atm_limit"] == "2500.00"
    assert data["currency"] == "USD"
    assert "remaining_limit" in data


def test_card_pagination():
    response = client.get("/cards/?limit=2&offset=0")

    assert response.status_code == 200

    data = response.json()

    assert data["limit"] == 2
    assert data["offset"] == 0
    assert len(data["cards"]) <= 2


# ==================================================
# TRANSACTION API TESTS
# ==================================================

from decimal import Decimal


def test_deposit_money():
    response = client.post(
        "/transactions/deposit",
        json={
            "account_id": "ACC001",
            "amount": "10.00"
        }
    )

    assert response.status_code == 200
    data = response.json()
    assert data["transaction_type"] == "DEPOSIT"
    assert data["amount"] == "10.00"
    assert data["status"] == "SUCCESS"


def test_deposit_invalid_account():
    response = client.post(
        "/transactions/deposit",
        json={
            "account_id": "INVALID001",
            "amount": "10.00"
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Account not found"


def test_withdraw_money():
    response = client.post(
        "/transactions/withdraw",
        json={
            "account_id": "ACC001",
            "amount": "5.00",
            "channel": "ONLINE"
        }
    )

    assert response.status_code == 200
    data = response.json()
    assert data["transaction_type"] == "WITHDRAWAL"
    assert data["amount"] == "5.00"
    assert data["status"] == "SUCCESS"


def test_withdraw_insufficient_funds():
    response = client.post(
        "/transactions/withdraw",
        json={
            "account_id": "ACC001",
            "amount": "999999999.00",
            "channel": "ONLINE"
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Insufficient funds"


def test_transfer_money():
    response = client.post(
        "/transactions/transfer",
        json={
            "from_account_id": "ACC001",
            "to_account_id": "ACC002",
            "amount": "5.00"
        }
    )

    assert response.status_code == 200
    data = response.json()
    assert data["from_account_id"] == "ACC001"
    assert data["to_account_id"] == "ACC002"
    assert data["amount"] == "5.00"
    assert data["status"] == "SUCCESS"


def test_transfer_to_same_account():
    response = client.post(
        "/transactions/transfer",
        json={
            "from_account_id": "ACC001",
            "to_account_id": "ACC001",
            "amount": "5.00"
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Cannot transfer to the same account"


def test_get_invalid_transaction():
    response = client.get("/transactions/INVALID001")

    assert response.status_code == 404
    assert response.json()["detail"] == "Transaction not found"


def test_flag_invalid_transaction():
    response = client.post(
        "/transactions/INVALID001/flag",
        json={"reason": "Suspicious activity"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Transaction not found"

def test_generate_monthly_statement():
    response = client.get(
        "/accounts/ACC001/statement?month=12&year=2026"
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content[:4] == b"%PDF"