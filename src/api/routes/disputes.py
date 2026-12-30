
from fastapi import APIRouter, HTTPException, Query

from src.api.schemas import DisputeCreate
from src.utils.dispute_service import (
    create_dispute,
    get_dispute,
    get_all_disputes
)

router = APIRouter(
    prefix="/disputes",
    tags=["Disputes"]
)


# 1. CREATE DISPUTE
@router.post("/")
def add_dispute(dispute: DisputeCreate):
    try:
        result = create_dispute(dispute.model_dump())

        return {
            "message": "Dispute created successfully",
            "dispute": result
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to create dispute"
        )


# 2. VIEW ALL DISPUTES WITH PAGINATION
@router.get("/")
def view_all_disputes(
    customer_id: str = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100)
):
    try:
        disputes = get_all_disputes(
            customer_id=customer_id,
            skip=skip,
            limit=limit
        )

        return {
            "total_disputes": len(disputes),
            "skip": skip,
            "limit": limit,
            "disputes": disputes
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve disputes"
        )


# 3. VIEW DISPUTE BY ID
@router.get("/{dispute_id}")
def view_dispute(dispute_id: str):
    try:
        dispute = get_dispute(dispute_id)

        if dispute is None:
            raise HTTPException(
                status_code=404,
                detail="Dispute not found"
            )

        return dispute

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve dispute"
        )
