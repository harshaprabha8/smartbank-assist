from dataclasses import dataclass
from datetime import date


@dataclass
class Customer:
    customer_id: str
    first_name: str
    last_name: str
    state: str
    customer_since: date
    risk_category: str

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"
