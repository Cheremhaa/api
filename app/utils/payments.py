from enum import Enum


class PaymentDuration(str, Enum):
    MONTHLY = "monthly"
    THREE_MONTHS = "three_months"
    SIX_MONTHS = "six_months"
    YEAR = "year"
