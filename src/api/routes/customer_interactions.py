
from fastapi import APIRouter, HTTPException, Query

from src.api.schemas import CustomerInteractionCreate
from src.utils.customer_interaction_service import (
    create_interaction,
    get_interaction,
    get_all_interactions
)

router = APIRouter(
    prefix="/customer-interactions",
    tags=["Customer Interactions"]
)


# 1. CREATE CUSTOMER INTERACTION
@router.post("/")
def add_customer_interaction(
    interaction: CustomerInteractionCreate
):
    try:
        result = create_interaction(
            interaction.model_dump()
        )

        return {
            "message": "Customer interaction created successfully",
            "interaction": result
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to create customer interaction"
        )


# 2. VIEW CUSTOMER INTERACTIONS WITH PAGINATION
@router.get("/")
def view_customer_interactions(
    customer_id: str = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100)
):
    try:
        interactions = get_all_interactions(
            customer_id=customer_id,
            skip=skip,
            limit=limit
        )

        return {
            "total_interactions": len(interactions),
            "skip": skip,
            "limit": limit,
            "interactions": interactions
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve customer interactions"
        )


# 3. VIEW INTERACTION BY ID
@router.get("/{interaction_id}")
def view_customer_interaction(interaction_id: str):
    try:
        interaction = get_interaction(interaction_id)

        if interaction is None:
            raise HTTPException(
                status_code=404,
                detail="Customer interaction not found"
            )

        return interaction

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve customer interaction"
        )
