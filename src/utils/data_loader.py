
import csv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"


def load_csv(filename):
    file_path = DATA_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(
            f"Banking data file not found: {file_path}"
        )

    with open(
        file_path,
        mode="r",
        newline="",
        encoding="utf-8"
    ) as file:
        reader = csv.DictReader(file)
        return list(reader)


def load_customers():
    return load_csv("customers.csv")


def load_accounts():
    return load_csv("accounts.csv")


def load_transactions():
    return load_csv("transactions.csv")


def load_cards():
    return load_csv("cards.csv")
