from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass
class Account:
    account_id: str
    customer_id: str
    account_type: str
    balance: Decimal
    status: str
    opened_date: date

    def get_balance(self):
        return self.balance

    def is_active(self):
        return self.status == "ACTIVE"
