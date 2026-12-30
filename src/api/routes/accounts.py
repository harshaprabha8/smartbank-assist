
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse
from datetime import date
from decimal import Decimal

from src.database.connection import get_connection
from src.utils.statement_exporter import export_statement_pdf

router = APIRouter(
    prefix="/accounts",
    tags=["Accounts"]
)


# 1. VIEW ALL ACCOUNTS
@router.get("/")
def get_all_accounts(
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0)
):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT COUNT(*) AS total FROM accounts")
        total = cursor.fetchone()["total"]

        query = """
            SELECT account_id, customer_id, account_type,
                   balance, status, opened_date
            FROM accounts
            ORDER BY account_id
            LIMIT %s OFFSET %s
        """

        cursor.execute(query, (limit, offset))
        accounts = cursor.fetchall()

        return {
            "total_accounts": total,
            "limit": limit,
            "offset": offset,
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


# 2. VIEW ACCOUNT BY ACCOUNT ID
@router.get("/{account_id}")
def get_account(account_id: str):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT account_id, customer_id, account_type,
                   balance, status, opened_date
            FROM accounts
            WHERE account_id = %s
        """

        cursor.execute(query, (account_id,))
        account = cursor.fetchone()

        if account is None:
            raise HTTPException(
                status_code=404,
                detail="Account not found"
            )

        return account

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


# 3. CHECK ACCOUNT BALANCE
@router.get("/{account_id}/balance")
def get_account_balance(account_id: str):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT account_id, customer_id, account_type,
                   balance, status
            FROM accounts
            WHERE account_id = %s
        """

        cursor.execute(query, (account_id,))
        account = cursor.fetchone()

        if account is None:
            raise HTTPException(
                status_code=404,
                detail="Account not found"
            )

        return account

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


# 4. VIEW ACCOUNT TRANSACTION HISTORY
@router.get("/{account_id}/transactions")
def get_account_transactions(
    account_id: str,
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0)
):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT account_id FROM accounts WHERE account_id = %s",
            (account_id,)
        )

        if cursor.fetchone() is None:
            raise HTTPException(
                status_code=404,
                detail="Account not found"
            )

        count_query = """
            SELECT COUNT(*) AS total
            FROM transactions
            WHERE account_id = %s
        """

        cursor.execute(count_query, (account_id,))
        total = cursor.fetchone()["total"]

        query = """
            SELECT *
            FROM transactions
            WHERE account_id = %s
            ORDER BY transaction_timestamp DESC
            LIMIT %s OFFSET %s
        """

        cursor.execute(query, (account_id, limit, offset))
        transactions = cursor.fetchall()

        return {
            "account_id": account_id,
            "total_transactions": total,
            "limit": limit,
            "offset": offset,
            "transactions": transactions
        }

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


# 5. GENERATE MONTHLY ACCOUNT STATEMENT PDF
@router.get("/{account_id}/statement")
def generate_monthly_statement(
    account_id: str,
    month: int = Query(..., ge=1, le=12),
    year: int = Query(..., ge=2000, le=2100)
):
    connection = None
    cursor = None

    try:
        # Calculate the selected month's date range
        month_start = date(year, month, 1)

        if month == 12:
            next_month_start = date(year + 1, 1, 1)
        else:
            next_month_start = date(year, month + 1, 1)

        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        # Get account details and current balance
        cursor.execute(
            """
            SELECT account_id, balance
            FROM accounts
            WHERE account_id = %s
            """,
            (account_id,)
        )

        account = cursor.fetchone()

        if account is None:
            raise HTTPException(
                status_code=404,
                detail="Account not found"
            )

        current_balance = Decimal(str(account["balance"]))

        # Retrieve successful transactions
        cursor.execute(
            """
            SELECT
                transaction_id,
                transaction_timestamp,
                transaction_type,
                amount,
                channel,
                location,
                status
            FROM transactions
            WHERE account_id = %s
              AND status = 'SUCCESS'
            ORDER BY transaction_timestamp ASC
            """,
            (account_id,)
        )

        all_transactions = cursor.fetchall()

        # Calculate balance movements
        def get_movement(transaction):
            transaction_type = transaction["transaction_type"]
            amount = Decimal(str(transaction["amount"]))

            if transaction_type == "DEPOSIT":
                return amount

            if transaction_type in ("WITHDRAWAL", "TRANSFER_OUT"):
                return -amount

            if transaction_type == "TRANSFER_IN":
                return amount

            return Decimal("0.00")

        opening_balance = current_balance
        monthly_net_movement = Decimal("0.00")
        monthly_transactions = []

        for txn in all_transactions:
            txn_date = txn["transaction_timestamp"].date()
            movement = get_movement(txn)

            # Reverse all movements after the selected month
            if txn_date >= next_month_start:
                opening_balance -= movement

            # Include transactions belonging to selected month
            elif month_start <= txn_date < next_month_start:
                monthly_transactions.append(txn)
                monthly_net_movement += movement

        closing_balance = opening_balance + monthly_net_movement

        # Calculate deposit and withdrawal totals
        total_deposits = sum(
            (
                Decimal(str(txn["amount"]))
                for txn in monthly_transactions
                if txn["transaction_type"] in ("DEPOSIT", "TRANSFER_IN")
            ),
            Decimal("0.00")
        )

        total_withdrawals = sum(
            (
                Decimal(str(txn["amount"]))
                for txn in monthly_transactions
                if txn["transaction_type"] in ("WITHDRAWAL", "TRANSFER_OUT")
            ),
            Decimal("0.00")
        )

        # Prepare statement data
        statement = {
            "account_id": account_id,
            "month": month,
            "year": year,
            "opening_balance": opening_balance,
            "closing_balance": closing_balance,
            "total_deposits": total_deposits,
            "total_withdrawals": total_withdrawals,
            "transactions": monthly_transactions
        }

        # Generate PDF using existing exporter
        pdf_path = export_statement_pdf(statement)

        return FileResponse(
            path=str(pdf_path),
            media_type="application/pdf",
            filename=pdf_path.name
        )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Monthly statement generation failed"
        )

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()
