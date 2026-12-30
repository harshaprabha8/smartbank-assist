
from datetime import datetime, timezone
from bson import ObjectId

from src.database.mongodb import get_mongodb


# 1. CREATE AI CONVERSATION
def create_conversation(conversation_data: dict):
    db = get_mongodb()

    conversation_data["created_at"] = datetime.now(timezone.utc)

    result = db["ai_conversation_history"].insert_one(
        conversation_data
    )

    conversation_data["conversation_id"] = str(result.inserted_id)

    # Remove MongoDB ObjectId before returning the response
    conversation_data.pop("_id", None)

    return conversation_data


# 2. GET CONVERSATION BY ID
def get_conversation(conversation_id: str):
    db = get_mongodb()

    if not ObjectId.is_valid(conversation_id):
        return None

    conversation = db["ai_conversation_history"].find_one({
        "_id": ObjectId(conversation_id)
    })

    if conversation is None:
        return None

    conversation["conversation_id"] = str(
        conversation.pop("_id")
    )

    return conversation


# 3. GET ALL CONVERSATIONS WITH PAGINATION
def get_all_conversations(
    customer_id: str = None,
    skip: int = 0,
    limit: int = 10
):
    db = get_mongodb()

    query = {}

    if customer_id:
        query["customer_id"] = customer_id

    conversations = []

    records = (
        db["ai_conversation_history"]
        .find(query)
        .sort("created_at", -1)
        .skip(skip)
        .limit(limit)
    )

    for conversation in records:
        conversation["conversation_id"] = str(
            conversation.pop("_id")
        )

        conversations.append(conversation)

    return conversations
