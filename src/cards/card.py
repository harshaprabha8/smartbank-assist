from dataclasses import dataclass
from decimal import Decimal
from datetime import date


@dataclass
class Card:
    card_id: str
    customer_id: str
    account_id: str
    card_type: str
    status: str
    credit_limit: Decimal
    card_network: str = ""
    issue_date: date | None = None
    expiry_date: date | None = None

    def is_active(self):
        return self.status == "ACTIVE"

    def get_credit_limit(self):
        return self.credit_limit

    def is_expired(self):
        if self.expiry_date is None:
            return False

        return self.expiry_date < date.today()

    def is_valid(self):
        return self.is_active() and not self.is_expired()

    def activate(self):
        if self.is_expired():
            raise ValueError("Expired card cannot be activated")

        self.status = "ACTIVE"

    def block(self):
        self.status = "BLOCKED"
