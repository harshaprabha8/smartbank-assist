
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from decimal import Decimal
from datetime import datetime, date
from typing import Literal
import uuid

from src.database.connection import get_connection


router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"]
)


# ==================================================
# REQUEST MODELS
# ==================================================

class DepositRequest(BaseModel):
    account_id: str
    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )


class WithdrawalRequest(BaseModel):
    account_id: str
    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )
    channel: Literal["ATM", "ONLINE", "MOBILE", "BRANCH"]
    card_id: str | None = None


class TransferRequest(BaseModel):
    from_account_id: str
    to_account_id: str
    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )


class FlagTransactionRequest(BaseModel):
    reason: str = Field(min_length=3, max_length=255)


# ==================================================
# 1. DEPOSIT MONEY
# ==================================================

@router.post("/deposit")
def deposit_money(request: DepositRequest):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        connection.start_transaction()

        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT account_id, customer_id, balance, status
            FROM accounts
            WHERE account_id = %s
            FOR UPDATE
        """

        cursor.execute(query, (request.account_id,))
        account = cursor.fetchone()

        if account is None:
            raise HTTPException(
                status_code=404,
                detail="Account not found"
            )

        if account["status"] != "ACTIVE":
            raise HTTPException(
                status_code=400,
                detail="Account is not active"
            )

        current_balance = Decimal(str(account["balance"]))
        deposit_amount = request.amount
        new_balance = current_balance + deposit_amount

        update_query = """
            UPDATE accounts
            SET balance = %s
            WHERE account_id = %s
        """

        cursor.execute(
            update_query,
            (new_balance, request.account_id)
        )

        transaction_id = "TXN" + uuid.uuid4().hex[:10].upper()

        insert_query = """
            INSERT INTO transactions (
                transaction_id,
                account_id,
                transaction_timestamp,
                transaction_type,
                amount,
                merchant_category,
                channel,
                location,
                status
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        cursor.execute(
            insert_query,
            (
                transaction_id,
                request.account_id,
                datetime.now(),
                "DEPOSIT",
                deposit_amount,
                "BANKING",
                "ONLINE",
                "SYNTHETIC",
                "SUCCESS"
            )
        )

        connection.commit()

        return {
            "message": "Deposit successful",
            "transaction_id": transaction_id,
            "account_id": request.account_id,
            "transaction_type": "DEPOSIT",
            "amount": str(deposit_amount),
            "previous_balance": str(current_balance),
            "updated_balance": str(new_balance),
            "status": "SUCCESS"
        }

    except HTTPException:
        if connection:
            connection.rollback()
        raise

    except Exception:
        if connection:
            connection.rollback()

        raise HTTPException(
            status_code=500,
            detail="Deposit operation failed"
        )

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# ==================================================
# 2. WITHDRAW MONEY
# ==================================================

@router.post("/withdraw")
def withdraw_money(request: WithdrawalRequest):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        connection.start_transaction()

        cursor = connection.cursor(dictionary=True)

        # 1. Check account
        query = """
            SELECT account_id, customer_id, balance, status
            FROM accounts
            WHERE account_id = %s
            FOR UPDATE
        """

        cursor.execute(query, (request.account_id,))
        account = cursor.fetchone()

        if account is None:
            raise HTTPException(
                status_code=404,
                detail="Account not found"
            )

        if account["status"] != "ACTIVE":
            raise HTTPException(
                status_code=400,
                detail="Account is not active"
            )

        current_balance = Decimal(str(account["balance"]))
        withdrawal_amount = request.amount

        # 2. Validate ATM card
        if request.channel == "ATM":

            if not request.card_id:
                raise HTTPException(
                    status_code=400,
                    detail="Card ID is required for ATM withdrawals"
                )

            card_query = """
                SELECT card_id, customer_id, account_id,
                       status, expiry_date
                FROM cards
                WHERE card_id = %s
            """

            cursor.execute(card_query, (request.card_id,))
            card = cursor.fetchone()

            if card is None:
                raise HTTPException(
                    status_code=404,
                    detail="Card not found"
                )

            if card["customer_id"] != account["customer_id"]:
                raise HTTPException(
                    status_code=400,
                    detail="Card does not belong to this customer"
                )

            if card["account_id"] != request.account_id:
                raise HTTPException(
                    status_code=400,
                    detail="Card is not linked to this account"
                )

            if card["status"] != "ACTIVE":
                raise HTTPException(
                    status_code=400,
                    detail="Card is not active"
                )

            if card["expiry_date"] < date.today():
                raise HTTPException(
                    status_code=400,
                    detail="Card has expired"
                )

        # 3. Check sufficient balance
        if withdrawal_amount > current_balance:
            raise HTTPException(
                status_code=400,
                detail="Insufficient funds"
            )

        # 4. Check daily ATM withdrawal limit per card
        if request.channel == "ATM":

            limit_query = """
                SELECT COALESCE(SUM(amount), 0) AS today_total
                FROM transactions
                WHERE card_id = %s
                  AND transaction_type = 'WITHDRAWAL'
                  AND channel = 'ATM'
                  AND status = 'SUCCESS'
                  AND DATE(transaction_timestamp) = CURDATE()
            """

            cursor.execute(
                limit_query,
                (request.card_id,)
            )

            result = cursor.fetchone()
            today_total = Decimal(str(result["today_total"]))

            daily_limit = Decimal("2500.00")
            remaining_limit = daily_limit - today_total

            if today_total + withdrawal_amount > daily_limit:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        "Daily ATM withdrawal limit exceeded. "
                        f"Remaining limit: ${remaining_limit:.2f}"
                    )
                )

        # 5. Calculate new balance
        new_balance = current_balance - withdrawal_amount

        # 6. Update account balance
        update_query = """
            UPDATE accounts
            SET balance = %s
            WHERE account_id = %s
        """

        cursor.execute(
            update_query,
            (new_balance, request.account_id)
        )

        # 7. Generate transaction ID
        transaction_id = "TXN" + uuid.uuid4().hex[:10].upper()

        # 8. Insert transaction record, including card ID
        insert_query = """
            INSERT INTO transactions (
                transaction_id,
                account_id,
                transaction_timestamp,
                transaction_type,
                amount,
                merchant_category,
                channel,
                location,
                status,
                card_id
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        cursor.execute(
            insert_query,
            (
                transaction_id,
                request.account_id,
                datetime.now(),
                "WITHDRAWAL",
                withdrawal_amount,
                "CASH",
                request.channel,
                "SYNTHETIC",
                "SUCCESS",
                request.card_id if request.channel == "ATM" else None
            )
        )

        # 9. Commit changes
        connection.commit()

        return {
            "message": "Withdrawal successful",
            "transaction_id": transaction_id,
            "account_id": request.account_id,
            "card_id": request.card_id,
            "transaction_type": "WITHDRAWAL",
            "channel": request.channel,
            "amount": str(withdrawal_amount),
            "previous_balance": str(current_balance),
            "updated_balance": str(new_balance),
            "status": "SUCCESS"
        }

    except HTTPException:
        if connection:
            connection.rollback()
        raise

    except Exception:
        if connection:
            connection.rollback()

        raise HTTPException(
            status_code=500,
            detail="Withdrawal operation failed"
        )

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# ==================================================
# 3. TRANSFER MONEY
# ==================================================

@router.post("/transfer")
def transfer_money(request: TransferRequest):

    connection = None
    cursor = None

    try:
        if request.from_account_id == request.to_account_id:
            raise HTTPException(
                status_code=400,
                detail="Cannot transfer to the same account"
            )

        connection = get_connection()
        connection.start_transaction()

        cursor = connection.cursor(dictionary=True)

        # Lock both accounts in a consistent order
        account_ids = sorted([
            request.from_account_id,
            request.to_account_id
        ])

        cursor.execute(
            """
            SELECT account_id, customer_id, balance, status
            FROM accounts
            WHERE account_id IN (%s, %s)
            ORDER BY account_id
            FOR UPDATE
            """,
            tuple(account_ids)
        )

        accounts = {
            account["account_id"]: account
            for account in cursor.fetchall()
        }

        sender = accounts.get(request.from_account_id)
        receiver = accounts.get(request.to_account_id)

        if sender is None:
            raise HTTPException(
                status_code=404,
                detail="Sender account not found"
            )

        if receiver is None:
            raise HTTPException(
                status_code=404,
                detail="Receiver account not found"
            )

        if sender["status"] != "ACTIVE":
            raise HTTPException(
                status_code=400,
                detail="Sender account is not active"
            )

        if receiver["status"] != "ACTIVE":
            raise HTTPException(
                status_code=400,
                detail="Receiver account is not active"
            )

        sender_balance = Decimal(str(sender["balance"]))
        receiver_balance = Decimal(str(receiver["balance"]))

        if request.amount > sender_balance:
            raise HTTPException(
                status_code=400,
                detail="Insufficient funds"
            )

        sender_new_balance = sender_balance - request.amount
        receiver_new_balance = receiver_balance + request.amount

        # Update sender
        cursor.execute(
            """
            UPDATE accounts
            SET balance = %s
            WHERE account_id = %s
            """,
            (sender_new_balance, request.from_account_id)
        )

        # Update receiver
        cursor.execute(
            """
            UPDATE accounts
            SET balance = %s
            WHERE account_id = %s
            """,
            (receiver_new_balance, request.to_account_id)
        )

        # Generate transaction IDs
        transfer_reference = "TRF" + uuid.uuid4().hex[:10].upper()
        debit_transaction_id = "TXN" + uuid.uuid4().hex[:10].upper()
        credit_transaction_id = "TXN" + uuid.uuid4().hex[:10].upper()

        insert_query = """
            INSERT INTO transactions (
                transaction_id,
                account_id,
                transaction_timestamp,
                transaction_type,
                amount,
                merchant_category,
                channel,
                location,
                status
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        # Insert sender transaction
        cursor.execute(
            insert_query,
            (
                debit_transaction_id,
                request.from_account_id,
                datetime.now(),
                "TRANSFER_OUT",
                request.amount,
                "BANKING",
                "ONLINE",
                "SYNTHETIC",
                "SUCCESS"
            )
        )

        # Insert receiver transaction
        cursor.execute(
            insert_query,
            (
                credit_transaction_id,
                request.to_account_id,
                datetime.now(),
                "TRANSFER_IN",
                request.amount,
                "BANKING",
                "ONLINE",
                "SYNTHETIC",
                "SUCCESS"
            )
        )

        connection.commit()

        return {
            "message": "Transfer successful",
            "transfer_reference": transfer_reference,
            "debit_transaction_id": debit_transaction_id,
            "credit_transaction_id": credit_transaction_id,
            "from_account_id": request.from_account_id,
            "to_account_id": request.to_account_id,
            "amount": str(request.amount),
            "sender_previous_balance": str(sender_balance),
            "sender_updated_balance": str(sender_new_balance),
            "receiver_previous_balance": str(receiver_balance),
            "receiver_updated_balance": str(receiver_new_balance),
            "status": "SUCCESS"
        }

    except HTTPException:
        if connection:
            connection.rollback()
        raise

    except Exception:
        if connection:
            connection.rollback()

        raise HTTPException(
            status_code=500,
            detail="Transfer operation failed"
        )

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# ==================================================
# 4. VIEW TRANSACTION STATUS
# ==================================================

@router.get("/{transaction_id}")
def get_transaction_status(transaction_id: str):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                transaction_id,
                account_id,
                transaction_timestamp,
                transaction_type,
                amount,
                merchant_category,
                channel,
                location,
                status,
                card_id
            FROM transactions
            WHERE transaction_id = %s
        """

        cursor.execute(query, (transaction_id,))
        transaction = cursor.fetchone()

        if transaction is None:
            raise HTTPException(
                status_code=404,
                detail="Transaction not found"
            )

        transaction["amount"] = str(transaction["amount"])

        return {
            "message": "Transaction details retrieved successfully",
            "transaction": transaction
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve transaction details"
        )

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# ==================================================
# 5. FLAG TRANSACTION FOR REVIEW
# ==================================================

@router.post("/{transaction_id}/flag")
def flag_transaction(
    transaction_id: str,
    request: FlagTransactionRequest
):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        connection.start_transaction()

        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT transaction_id, review_status
            FROM transactions
            WHERE transaction_id = %s
            FOR UPDATE
        """

        cursor.execute(query, (transaction_id,))
        transaction = cursor.fetchone()

        if transaction is None:
            raise HTTPException(
                status_code=404,
                detail="Transaction not found"
            )

        if transaction["review_status"] == "FLAGGED":
            raise HTTPException(
                status_code=400,
                detail="Transaction is already flagged"
            )

        update_query = """
            UPDATE transactions
            SET review_status = %s,
                review_reason = %s
            WHERE transaction_id = %s
        """

        cursor.execute(
            update_query,
            ("FLAGGED", request.reason.strip(), transaction_id)
        )

        connection.commit()

        return {
            "message": "Transaction flagged for review successfully",
            "transaction_id": transaction_id,
            "review_status": "FLAGGED",
            "review_reason": request.reason.strip()
        }

    except HTTPException:
        if connection:
            connection.rollback()
        raise

    except Exception:
        if connection:
            connection.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to flag transaction"
        )

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()
