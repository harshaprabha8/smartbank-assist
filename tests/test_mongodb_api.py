
from unittest.mock import patch
from fastapi.testclient import TestClient

from src.api.main import app

client = TestClient(app)


# CUSTOMER INTERACTION API TESTS

@patch("src.api.routes.customer_interactions.create_interaction")
def test_create_customer_interaction(mock_create):
    mock_create.return_value = {
        "interaction_id": "507f1f77bcf86cd799439011",
        "customer_id": "CUST001",
        "interaction_type": "Complaint",
        "channel": "Email",
        "description": "Test customer complaint",
        "status": "Open"
    }

    response = client.post(
        "/customer-interactions/",
        json={
            "customer_id": "CUST001",
            "interaction_type": "Complaint",
            "channel": "Email",
            "description": "Test customer complaint",
            "status": "Open"
        }
    )

    assert response.status_code == 200
    assert response.json()["interaction"]["customer_id"] == "CUST001"


@patch("src.api.routes.customer_interactions.get_all_interactions")
def test_get_all_customer_interactions(mock_get):
    mock_get.return_value = [
        {"interaction_id": "507f1f77bcf86cd799439011",
         "customer_id": "CUST001"}
    ]

    response = client.get("/customer-interactions/")

    assert response.status_code == 200
    assert response.json()["total_interactions"] == 1


@patch("src.api.routes.customer_interactions.get_interaction")
def test_get_customer_interaction_by_id(mock_get):
    mock_get.return_value = {
        "interaction_id": "507f1f77bcf86cd799439011",
        "customer_id": "CUST001"
    }

    response = client.get(
        "/customer-interactions/507f1f77bcf86cd799439011"
    )

    assert response.status_code == 200
    assert response.json()["customer_id"] == "CUST001"


@patch("src.api.routes.customer_interactions.get_interaction")
def test_get_invalid_customer_interaction(mock_get):
    mock_get.return_value = None

    response = client.get(
        "/customer-interactions/507f1f77bcf86cd799439011"
    )

    assert response.status_code == 404


# DISPUTE API TESTS

@patch("src.api.routes.disputes.create_dispute")
def test_create_dispute(mock_create):
    mock_create.return_value = {
        "dispute_id": "507f1f77bcf86cd799439012",
        "customer_id": "CUST001",
        "transaction_id": "TXN001",
        "dispute_type": "Unauthorized Transaction",
        "description": "Test dispute",
        "status": "Open"
    }

    response = client.post(
        "/disputes/",
        json={
            "customer_id": "CUST001",
            "transaction_id": "TXN001",
            "dispute_type": "Unauthorized Transaction",
            "description": "Test dispute",
            "status": "Open"
        }
    )

    assert response.status_code == 200
    assert response.json()["dispute"]["customer_id"] == "CUST001"


@patch("src.api.routes.disputes.get_all_disputes")
def test_get_all_disputes(mock_get):
    mock_get.return_value = [{"dispute_id": "D001"}]

    response = client.get("/disputes/")

    assert response.status_code == 200
    assert response.json()["total_disputes"] == 1


@patch("src.api.routes.disputes.get_dispute")
def test_get_dispute_by_id(mock_get):
    mock_get.return_value = {"dispute_id": "D001"}

    response = client.get("/disputes/507f1f77bcf86cd799439012")

    assert response.status_code == 200
    assert response.json()["dispute_id"] == "D001"


@patch("src.api.routes.disputes.get_dispute")
def test_get_invalid_dispute(mock_get):
    mock_get.return_value = None

    response = client.get("/disputes/507f1f77bcf86cd799439012")

    assert response.status_code == 404


# APPLICATION METADATA API TESTS

@patch("src.api.routes.application_metadata.create_application_metadata")
def test_create_application_metadata(mock_create):
    mock_create.return_value = {
        "metadata_id": "507f1f77bcf86cd799439013",
        "customer_id": "CUST001",
        "application_type": "Loan",
        "application_status": "Pending",
        "details": {"amount": 5000}
    }

    response = client.post(
        "/application-metadata/",
        json={
            "customer_id": "CUST001",
            "application_type": "Loan",
            "application_status": "Pending",
            "details": {"amount": 5000}
        }
    )

    assert response.status_code == 200
    assert response.json()["metadata"]["customer_id"] == "CUST001"


@patch("src.api.routes.application_metadata.get_all_application_metadata")
def test_get_all_application_metadata(mock_get):
    mock_get.return_value = [{"customer_id": "CUST001"}]

    response = client.get("/application-metadata/")

    assert response.status_code == 200
    assert response.json()["total_records"] == 1


@patch("src.api.routes.application_metadata.get_application_metadata")
def test_get_application_metadata_by_id(mock_get):
    mock_get.return_value = {"customer_id": "CUST001"}

    response = client.get("/application-metadata/507f1f77bcf86cd799439013")

    assert response.status_code == 200
    assert response.json()["customer_id"] == "CUST001"


@patch("src.api.routes.application_metadata.get_application_metadata")
def test_get_invalid_application_metadata(mock_get):
    mock_get.return_value = None

    response = client.get("/application-metadata/507f1f77bcf86cd799439013")

    assert response.status_code == 404


# AI CONVERSATION API TESTS

@patch("src.api.routes.ai_conversations.create_conversation")
def test_create_ai_conversation(mock_create):
    mock_create.return_value = {
        "conversation_id": "507f1f77bcf86cd799439014",
        "customer_id": "CUST001",
        "conversation_type": "Balance Inquiry",
        "message": "What is my balance?",
        "response": "Please check your account balance."
    }

    response = client.post(
        "/ai-conversations/",
        json={
            "customer_id": "CUST001",
            "conversation_type": "Balance Inquiry",
            "message": "What is my balance?",
            "response": "Please check your account balance."
        }
    )

    assert response.status_code == 200
    assert response.json()["conversation"]["customer_id"] == "CUST001"


@patch("src.api.routes.ai_conversations.get_all_conversations")
def test_get_all_ai_conversations(mock_get):
    mock_get.return_value = [{"customer_id": "CUST001"}]

    response = client.get("/ai-conversations/")

    assert response.status_code == 200
    assert response.json()["total_conversations"] == 1


@patch("src.api.routes.ai_conversations.get_conversation")
def test_get_ai_conversation_by_id(mock_get):
    mock_get.return_value = {"customer_id": "CUST001"}

    response = client.get("/ai-conversations/507f1f77bcf86cd799439014")

    assert response.status_code == 200
    assert response.json()["customer_id"] == "CUST001"


@patch("src.api.routes.ai_conversations.get_conversation")
def test_get_invalid_ai_conversation(mock_get):
    mock_get.return_value = None

    response = client.get("/ai-conversations/507f1f77bcf86cd799439014")

    assert response.status_code == 404


# INPUT VALIDATION TESTS

def test_customer_interaction_rejects_invalid_input():
    response = client.post(
        "/customer-interactions/",
        json={
            "customer_id": "",
            "interaction_type": "Complaint",
            "channel": "Email",
            "description": "Test customer complaint"
        }
    )

    assert response.status_code == 422


def test_dispute_rejects_invalid_input():
    response = client.post(
        "/disputes/",
        json={
            "customer_id": "CUST001",
            "transaction_id": "",
            "dispute_type": "Unauthorized Transaction",
            "description": "Test dispute"
        }
    )

    assert response.status_code == 422


def test_application_metadata_rejects_invalid_input():
    response = client.post(
        "/application-metadata/",
        json={
            "customer_id": "",
            "application_type": "Loan",
            "application_status": "Pending",
            "details": {"amount": 5000}
        }
    )

    assert response.status_code == 422


def test_ai_conversation_rejects_invalid_input():
    response = client.post(
        "/ai-conversations/",
        json={
            "customer_id": "CUST001",
            "conversation_type": "Balance Inquiry",
            "message": "",
            "response": "Please check your account balance."
        }
    )

    assert response.status_code == 422

