
from datetime import datetime, timezone
from bson import ObjectId

from src.database.mongodb import get_mongodb


# 1. CREATE DISPUTE
def create_dispute(dispute_data: dict):
    db = get_mongodb()

    dispute_data["created_at"] = datetime.now(timezone.utc)

    result = db["dispute_details"].insert_one(dispute_data)

    dispute_data["dispute_id"] = str(result.inserted_id)
    dispute_data.pop("_id", None)

    return dispute_data


# 2. GET DISPUTE BY ID
def get_dispute(dispute_id: str):
    db = get_mongodb()

    if not ObjectId.is_valid(dispute_id):
        return None

    dispute = db["dispute_details"].find_one({
        "_id": ObjectId(dispute_id)
    })

    if dispute is None:
        return None

    dispute["dispute_id"] = str(dispute.pop("_id"))

    return dispute


# 3. GET ALL DISPUTES WITH PAGINATION
def get_all_disputes(
    customer_id: str = None,
    skip: int = 0,
    limit: int = 10
):
    db = get_mongodb()

    query = {}

    if customer_id:
        query["customer_id"] = customer_id

    disputes = []

    records = (
        db["dispute_details"]
        .find(query)
        .sort("created_at", -1)
        .skip(skip)
        .limit(limit)
    )

    for dispute in records:
        dispute["dispute_id"] = str(dispute.pop("_id"))
        disputes.append(dispute)

    return disputes
