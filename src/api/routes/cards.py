
from fastapi import APIRouter, HTTPException, Query
from decimal import Decimal
from datetime import date

from src.database.connection import get_connection

router = APIRouter(
    prefix="/cards",
    tags=["Cards"]
)


# ==================================================
# 1. VIEW ALL CARDS
# ==================================================

@router.get("/")
def get_all_cards(
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0)
):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT COUNT(*) AS total FROM cards")
        total = cursor.fetchone()["total"]

        query = """
            SELECT card_id, customer_id, account_id,
                   card_type, card_network, issue_date,
                   expiry_date, status, credit_limit
            FROM cards
            ORDER BY card_id
            LIMIT %s OFFSET %s
        """

        cursor.execute(query, (limit, offset))
        cards = cursor.fetchall()

        return {
            "total_cards": total,
            "limit": limit,
            "offset": offset,
            "cards": cards
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Database operation failed"
        )

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# ==================================================
# 2. VIEW CARD BY CARD ID
# ==================================================

@router.get("/{card_id}")
def get_card(card_id: str):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT card_id, customer_id, account_id,
                   card_type, card_network, issue_date,
                   expiry_date, status, credit_limit
            FROM cards
            WHERE card_id = %s
        """

        cursor.execute(query, (card_id,))
        card = cursor.fetchone()

        if card is None:
            raise HTTPException(
                status_code=404,
                detail="Card not found"
            )

        return card

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Database operation failed"
        )

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# ==================================================
# 3. CHECK DAILY ATM WITHDRAWAL LIMIT
# ==================================================

@router.get("/{card_id}/daily-limit")
def get_card_daily_limit(card_id: str):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        # 1. Check whether card exists
        card_query = """
            SELECT card_id, customer_id, account_id, status
            FROM cards
            WHERE card_id = %s
        """

        cursor.execute(card_query, (card_id,))
        card = cursor.fetchone()

        if card is None:
            raise HTTPException(
                status_code=404,
                detail="Card not found"
            )

        # 2. Define daily ATM limit
        daily_limit = Decimal("2500.00")

        # 3. Calculate today's successful ATM withdrawals
        limit_query = """
            SELECT COALESCE(SUM(amount), 0) AS today_total
            FROM transactions
            WHERE card_id = %s
              AND transaction_type = 'WITHDRAWAL'
              AND channel = 'ATM'
              AND status = 'SUCCESS'
              AND DATE(transaction_timestamp) = CURDATE()
        """

        cursor.execute(limit_query, (card_id,))
        result = cursor.fetchone()

        amount_withdrawn = Decimal(str(result["today_total"]))

        # 4. Calculate remaining limit
        remaining_limit = max(
            Decimal("0.00"),
            daily_limit - amount_withdrawn
        )

        # 5. Return daily limit details
        return {
            "message": "Daily ATM withdrawal limit retrieved successfully",
            "card_id": card["card_id"],
            "account_id": card["account_id"],
            "card_status": card["status"],
            "daily_atm_limit": str(daily_limit),
            "amount_withdrawn_today": str(amount_withdrawn),
            "remaining_limit": str(remaining_limit),
            "currency": "USD",
            "date": str(date.today())
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve daily ATM withdrawal limit"
        )

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()
