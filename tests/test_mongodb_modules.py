
from unittest.mock import MagicMock

import pytest
from bson import ObjectId

from src.utils import (
    customer_interaction_service,
    dispute_service,
    application_metadata_service,
    ai_conversation_service
)


@pytest.fixture
def mock_db(monkeypatch):
    """Mock MongoDB for all four service modules."""

    db = MagicMock()

    for service in [
        customer_interaction_service,
        dispute_service,
        application_metadata_service,
        ai_conversation_service
    ]:
        monkeypatch.setattr(service, "get_mongodb", lambda: db)

    return db


# CUSTOMER INTERACTION TESTS

def test_create_interaction(mock_db):
    mock_db["customer_interactions"].insert_one.return_value.inserted_id = ObjectId()

    data = {
        "customer_id": "C001",
        "interaction_type": "Complaint",
        "channel": "Email",
        "description": "Test customer complaint",
        "status": "Open"
    }

    result = customer_interaction_service.create_interaction(data)

    assert result["customer_id"] == "C001"
    assert "interaction_id" in result
    assert "created_at" in result
    assert "_id" not in result


def test_get_interaction(mock_db):
    interaction_id = ObjectId()

    mock_db["customer_interactions"].find_one.return_value = {
        "_id": interaction_id,
        "customer_id": "C001",
        "description": "Test interaction"
    }

    result = customer_interaction_service.get_interaction(str(interaction_id))

    assert result["interaction_id"] == str(interaction_id)
    assert result["customer_id"] == "C001"
    assert "_id" not in result


def test_get_all_interactions(mock_db):
    interaction_id = ObjectId()

    mock_cursor = mock_db["customer_interactions"].find.return_value
    mock_cursor.sort.return_value.skip.return_value.limit.return_value = [
        {
            "_id": interaction_id,
            "customer_id": "C001"
        }
    ]

    result = customer_interaction_service.get_all_interactions()

    assert len(result) == 1
    assert result[0]["customer_id"] == "C001"
    assert result[0]["interaction_id"] == str(interaction_id)


def test_get_interaction_invalid_id(mock_db):
    result = customer_interaction_service.get_interaction("invalid-id")

    assert result is None


# DISPUTE TESTS

def test_create_dispute(mock_db):
    mock_db["dispute_details"].insert_one.return_value.inserted_id = ObjectId()

    data = {
        "customer_id": "C001",
        "transaction_id": "T001",
        "dispute_type": "Unauthorized Transaction",
        "description": "Test dispute",
        "status": "Open"
    }

    result = dispute_service.create_dispute(data)

    assert result["customer_id"] == "C001"
    assert "dispute_id" in result
    assert "created_at" in result
    assert "_id" not in result


def test_get_dispute(mock_db):
    dispute_id = ObjectId()

    mock_db["dispute_details"].find_one.return_value = {
        "_id": dispute_id,
        "customer_id": "C001"
    }

    result = dispute_service.get_dispute(str(dispute_id))

    assert result["dispute_id"] == str(dispute_id)
    assert result["customer_id"] == "C001"


def test_get_all_disputes(mock_db):
    dispute_id = ObjectId()

    mock_cursor = mock_db["dispute_details"].find.return_value
    mock_cursor.sort.return_value.skip.return_value.limit.return_value = [
        {
            "_id": dispute_id,
            "customer_id": "C001"
        }
    ]

    result = dispute_service.get_all_disputes()

    assert len(result) == 1
    assert result[0]["customer_id"] == "C001"
    assert result[0]["dispute_id"] == str(dispute_id)


def test_get_dispute_invalid_id(mock_db):
    result = dispute_service.get_dispute("invalid-id")

    assert result is None


# APPLICATION METADATA TESTS

def test_create_application_metadata(mock_db):
    mock_db["application_metadata"].insert_one.return_value.inserted_id = ObjectId()

    data = {
        "customer_id": "C001",
        "application_type": "Loan",
        "application_status": "Pending",
        "details": {"amount": 5000}
    }

    result = application_metadata_service.create_application_metadata(data)

    assert result["customer_id"] == "C001"
    assert "metadata_id" in result or "application_metadata_id" in result
    assert "created_at" in result
    assert "_id" not in result


def test_get_application_metadata(mock_db):
    metadata_id = ObjectId()

    mock_db["application_metadata"].find_one.return_value = {
        "_id": metadata_id,
        "customer_id": "C001"
    }

    result = application_metadata_service.get_application_metadata(
        str(metadata_id)
    )

    assert result is not None
    assert result["customer_id"] == "C001"
    assert "_id" not in result


def test_get_all_application_metadata(mock_db):
    metadata_id = ObjectId()

    mock_cursor = mock_db["application_metadata"].find.return_value
    mock_cursor.sort.return_value.skip.return_value.limit.return_value = [
        {
            "_id": metadata_id,
            "customer_id": "C001"
        }
    ]

    result = application_metadata_service.get_all_application_metadata()

    assert len(result) == 1
    assert result[0]["customer_id"] == "C001"
    assert result[0]["metadata_id"] == str(metadata_id)


def test_get_application_metadata_invalid_id(mock_db):
    result = application_metadata_service.get_application_metadata("invalid-id")

    assert result is None


# AI CONVERSATION TESTS

def test_create_conversation(mock_db):
    mock_db["ai_conversation_history"].insert_one.return_value.inserted_id = ObjectId()

    data = {
        "customer_id": "C001",
        "conversation_type": "Balance Inquiry",
        "message": "What is my balance?",
        "response": "Please check your account balance."
    }

    result = ai_conversation_service.create_conversation(data)

    assert result["customer_id"] == "C001"
    assert "conversation_id" in result
    assert "created_at" in result
    assert "_id" not in result


def test_get_conversation(mock_db):
    conversation_id = ObjectId()

    mock_db["ai_conversation_history"].find_one.return_value = {
        "_id": conversation_id,
        "customer_id": "C001"
    }

    result = ai_conversation_service.get_conversation(str(conversation_id))

    assert result["conversation_id"] == str(conversation_id)
    assert result["customer_id"] == "C001"


def test_get_all_conversations(mock_db):
    conversation_id = ObjectId()

    mock_cursor = mock_db["ai_conversation_history"].find.return_value
    mock_cursor.sort.return_value.skip.return_value.limit.return_value = [
        {
            "_id": conversation_id,
            "customer_id": "C001"
        }
    ]

    result = ai_conversation_service.get_all_conversations()

    assert len(result) == 1
    assert result[0]["customer_id"] == "C001"
    assert result[0]["conversation_id"] == str(conversation_id)

def test_get_conversation_invalid_id(mock_db):
    result = ai_conversation_service.get_conversation("invalid-id")

    assert result is None
