import os
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb://localhost:27017/"
)

MONGO_DATABASE = os.getenv(
    "MONGO_DATABASE",
    "smartbank"
)

client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
)

def get_mongodb():
    try:
        client.admin.command("ping")
        return client[MONGO_DATABASE]
    except ConnectionFailure as error:
        raise ConnectionFailure(
            f"MongoDB connection failed: {error}"
        )

def close_mongodb():
    client.close()
