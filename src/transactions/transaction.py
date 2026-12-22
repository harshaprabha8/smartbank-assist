from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal


@dataclass
class Transaction:
    transaction_id: str
    account_id: str
    transaction_timestamp: datetime
    transaction_type: str
    amount: Decimal
    merchant_category: str
    channel: str
    location: str
    status: str
