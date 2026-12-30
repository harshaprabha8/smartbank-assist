
from fastapi import APIRouter, HTTPException, Query

from src.api.schemas import ApplicationMetadataCreate
from src.utils.application_metadata_service import (
    create_application_metadata,
    get_application_metadata,
    get_all_application_metadata
)

router = APIRouter(
    prefix="/application-metadata",
    tags=["Application Metadata"]
)


# 1. CREATE APPLICATION METADATA
@router.post("/")
def add_application_metadata(metadata: ApplicationMetadataCreate):
    try:
        result = create_application_metadata(
            metadata.model_dump()
        )

        return {
            "message": "Application metadata created successfully",
            "metadata": result
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to create application metadata"
        )


# 2. VIEW ALL APPLICATION METADATA WITH PAGINATION
@router.get("/")
def view_all_application_metadata(
    customer_id: str = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100)
):
    try:
        records = get_all_application_metadata(
            customer_id=customer_id,
            skip=skip,
            limit=limit
        )

        return {
            "total_records": len(records),
            "skip": skip,
            "limit": limit,
            "metadata": records
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve application metadata"
        )


# 3. VIEW APPLICATION METADATA BY ID
@router.get("/{metadata_id}")
def view_application_metadata(metadata_id: str):
    try:
        metadata = get_application_metadata(metadata_id)

        if metadata is None:
            raise HTTPException(
                status_code=404,
                detail="Application metadata not found"
            )

        return metadata

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve application metadata"
        )
