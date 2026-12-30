
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


# CUSTOMER INTERACTION

class CustomerInteractionCreate(BaseModel):
    customer_id: str = Field(..., min_length=1)
    interaction_type: str = Field(..., min_length=1)
    channel: str = Field(..., min_length=1)
    description: str = Field(..., min_length=5)
    status: str = Field(default="Open", min_length=1)


class CustomerInteractionResponse(CustomerInteractionCreate):
    interaction_id: str
    created_at: datetime


# DISPUTE

class DisputeCreate(BaseModel):
    customer_id: str = Field(..., min_length=1)
    transaction_id: str = Field(..., min_length=1)
    dispute_type: str = Field(..., min_length=1)
    description: str = Field(..., min_length=5)
    status: str = Field(default="Open", min_length=1)


# APPLICATION METADATA

class ApplicationMetadataCreate(BaseModel):
    customer_id: str = Field(..., min_length=1)
    application_type: str = Field(..., min_length=1)
    application_status: str = Field(..., min_length=1)
    details: dict[str, Any] = Field(default_factory=dict)


# AI CONVERSATION HISTORY

class AIConversationCreate(BaseModel):
    customer_id: str = Field(..., min_length=1)
    conversation_type: str = Field(..., min_length=1)
    message: str = Field(..., min_length=1)
    response: str = Field(..., min_length=1)
