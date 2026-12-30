
from fastapi import APIRouter, HTTPException, Query

from src.api.schemas import AIConversationCreate
from src.utils.ai_conversation_service import (
    create_conversation,
    get_conversation,
    get_all_conversations
)

router = APIRouter(
    prefix="/ai-conversations",
    tags=["AI Conversation History"]
)


# 1. CREATE AI CONVERSATION
@router.post("/")
def add_ai_conversation(conversation: AIConversationCreate):
    try:
        result = create_conversation(
            conversation.model_dump()
        )

        return {
            "message": "AI conversation saved successfully",
            "conversation": result
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to save AI conversation"
        )


# 2. VIEW ALL AI CONVERSATIONS WITH PAGINATION
@router.get("/")
def view_all_ai_conversations(
    customer_id: str = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100)
):
    try:
        conversations = get_all_conversations(
            customer_id=customer_id,
            skip=skip,
            limit=limit
        )

        return {
            "total_conversations": len(conversations),
            "skip": skip,
            "limit": limit,
            "conversations": conversations
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve AI conversations"
        )


# 3. VIEW AI CONVERSATION BY ID
@router.get("/{conversation_id}")
def view_ai_conversation(conversation_id: str):
    try:
        conversation = get_conversation(conversation_id)

        if conversation is None:
            raise HTTPException(
                status_code=404,
                detail="AI conversation not found"
            )

        return conversation

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve AI conversation"
        )
