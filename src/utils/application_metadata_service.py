
from datetime import datetime, timezone
from bson import ObjectId

from src.database.mongodb import get_mongodb


# 1. CREATE APPLICATION METADATA
def create_application_metadata(metadata_data: dict):
    db = get_mongodb()

    metadata_data["created_at"] = datetime.now(timezone.utc)

    result = db["application_metadata"].insert_one(metadata_data)

    metadata_data["metadata_id"] = str(result.inserted_id)
    metadata_data.pop("_id", None)

    return metadata_data


# 2. GET APPLICATION METADATA BY ID
def get_application_metadata(metadata_id: str):
    db = get_mongodb()

    if not ObjectId.is_valid(metadata_id):
        return None

    metadata = db["application_metadata"].find_one({
        "_id": ObjectId(metadata_id)
    })

    if metadata is None:
        return None

    metadata["metadata_id"] = str(metadata.pop("_id"))

    return metadata


# 3. GET ALL APPLICATION METADATA WITH PAGINATION
def get_all_application_metadata(
    customer_id: str = None,
    skip: int = 0,
    limit: int = 10
):
    db = get_mongodb()

    query = {}

    if customer_id:
        query["customer_id"] = customer_id

    metadata_records = []

    records = (
        db["application_metadata"]
        .find(query)
        .sort("created_at", -1)
        .skip(skip)
        .limit(limit)
    )

    for metadata in records:
        metadata["metadata_id"] = str(metadata.pop("_id"))
        metadata_records.append(metadata)

    return metadata_records
