
from datetime import datetime, timezone
from bson import ObjectId
from src.database.mongodb import get_mongodb


# 1. CREATE CUSTOMER INTERACTION
def create_interaction(interaction_data: dict):
    db = get_mongodb()

    interaction_data["created_at"] = datetime.now(timezone.utc)

    result = db["customer_interactions"].insert_one(interaction_data)

    interaction_data["interaction_id"] = str(result.inserted_id)
    interaction_data.pop("_id", None)

    return interaction_data


# 2. GET CUSTOMER INTERACTION BY ID
def get_interaction(interaction_id: str):
    db = get_mongodb()

    if not ObjectId.is_valid(interaction_id):
        return None

    interaction = db["customer_interactions"].find_one({
        "_id": ObjectId(interaction_id)
    })

    if interaction is None:
        return None

    interaction["interaction_id"] = str(interaction.pop("_id"))

    return interaction


# 3. GET ALL CUSTOMER INTERACTIONS WITH PAGINATION
def get_all_interactions(
    customer_id: str = None,
    skip: int = 0,
    limit: int = 10
):
    db = get_mongodb()

    query = {}

    if customer_id:
        query["customer_id"] = customer_id

    interactions = []

    records = (
        db["customer_interactions"]
        .find(query)
        .sort("created_at", -1)
        .skip(skip)
        .limit(limit)
    )

    for interaction in records:
        interaction["interaction_id"] = str(
            interaction.pop("_id")
        )
        interactions.append(interaction)

    return interactions
