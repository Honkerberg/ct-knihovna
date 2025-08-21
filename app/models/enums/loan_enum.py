from enum import Enum


class LoanStatus(str, Enum):
    """Enum for loan status"""
    ACTIVE = "Vypůjčeno"
    RETURNED = "Vráceno"
    OVERDUE = "Po termínu vrácení"
