
from fastapi import APIRouter, HTTPException, Query
from src.database.connection import get_connection

router = APIRouter(
    prefix="/customers",
    tags=["Customers"]
)


# 1. VIEW ALL CUSTOMERS
@router.get("/")
def get_all_customers(
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0)
):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        count_query = """
            SELECT COUNT(*) AS total
            FROM customers
        """

        cursor.execute(count_query)
        total = cursor.fetchone()["total"]

        query = """
            SELECT customer_id, first_name, last_name,
                   state, customer_since, risk_category
            FROM customers
            ORDER BY customer_id
            LIMIT %s OFFSET %s
        """

        cursor.execute(query, (limit, offset))
        customers = cursor.fetchall()

        return {
            "total_customers": total,
            "limit": limit,
            "offset": offset,
            "customers": customers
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


# 2. VIEW CUSTOMER BY CUSTOMER ID
@router.get("/{customer_id}")
def get_customer(customer_id: str):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT customer_id, first_name, last_name,
                   state, customer_since, risk_category
            FROM customers
            WHERE customer_id = %s
        """

        cursor.execute(query, (customer_id,))
        customer = cursor.fetchone()

        if customer is None:
            raise HTTPException(
                status_code=404,
                detail="Customer not found"
            )

        return customer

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


# 3. VIEW CUSTOMER ACCOUNTS
@router.get("/{customer_id}/accounts")
def get_customer_accounts(customer_id: str):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT account_id, customer_id, account_type,
                   balance, status, opened_date
            FROM accounts
            WHERE customer_id = %s
            ORDER BY account_id
        """

        cursor.execute(query, (customer_id,))
        accounts = cursor.fetchall()

        return {
            "customer_id": customer_id,
            "total_accounts": len(accounts),
            "accounts": accounts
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

# 4. VIEW CUSTOMER CARDS
@router.get("/{customer_id}/cards")
def get_customer_cards(customer_id: str):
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
            WHERE customer_id = %s
            ORDER BY card_id
        """

        cursor.execute(query, (customer_id,))
        cards = cursor.fetchall()

        return {
            "customer_id": customer_id,
            "total_cards": len(cards),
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
