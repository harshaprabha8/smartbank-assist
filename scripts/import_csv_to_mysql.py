
import csv
import os
from pathlib import Path
from decimal import Decimal
from datetime import datetime
from getpass import getpass

import mysql.connector


ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"


def read_csv(filename):
    file_path = DATA_DIR / filename

    with file_path.open("r", newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def import_cards(cursor):
    rows = read_csv("cards.csv")

    query = """
        INSERT INTO cards (
            card_id, customer_id, account_id, card_type,
            card_network, issue_date, expiry_date, status, credit_limit
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    inserted = 0
    skipped = 0

    for row in rows:
        cursor.execute(
            "SELECT card_id FROM cards WHERE card_id = %s",
            (row["card_id"],)
        )

        if cursor.fetchone():
            skipped += 1
            continue

        values = (
            row["card_id"],
            row["customer_id"],
            row["account_id"],
            row["card_type"],
            row["card_network"],
            row["issue_date"],
            row["expiry_date"],
            row["status"],
            Decimal(row["credit_limit"])
        )

        cursor.execute(query, values)
        inserted += 1

    return inserted, skipped


def import_transactions(cursor):
    rows = read_csv("transactions.csv")

    query = """
        INSERT INTO transactions (
            transaction_id, account_id, transaction_timestamp,
            transaction_type, amount, merchant_category,
            channel, location, status
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    inserted = 0
    skipped = 0

    for row in rows:
        cursor.execute(
            """SELECT transaction_id FROM transactions
               WHERE transaction_id = %s""",
            (row["transaction_id"],)
        )

        if cursor.fetchone():
            skipped += 1
            continue

        timestamp = datetime.fromisoformat(
            row["transaction_timestamp"]
        )

        values = (
            row["transaction_id"],
            row["account_id"],
            timestamp,
            row["transaction_type"],
            Decimal(row["amount"]),
            row["merchant_category"],
            row["channel"],
            row["location"],
            row["status"]
        )

        cursor.execute(query, values)
        inserted += 1

    return inserted, skipped


def main():
    password = getpass("Enter MySQL password: ")

    connection = mysql.connector.connect(
        host=os.getenv("SMARTBANK_DB_HOST", "localhost"),
        user=os.getenv("SMARTBANK_DB_USER", "root"),
        password=password,
        database=os.getenv("SMARTBANK_DB_NAME", "smartbank")
    )

    cursor = connection.cursor()

    try:
        card_inserted, card_skipped = import_cards(cursor)
        transaction_inserted, transaction_skipped = (
            import_transactions(cursor)
        )

        connection.commit()

        print("\n========== MIGRATION SUCCESS ==========")
        print(f"Cards inserted: {card_inserted}")
        print(f"Cards skipped: {card_skipped}")
        print(f"Transactions inserted: {transaction_inserted}")
        print(f"Transactions skipped: {transaction_skipped}")
        print("=======================================")

    except Exception as error:
        connection.rollback()
        print("\nMigration failed. Changes rolled back.")
        print("Error:", error)

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    main()
