from enum import StrEnum


class RequestStatus(StrEnum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    APPROVED = "approved"
    REJECTED = "rejected"


class ExpenseCategory(StrEnum):
    FOOD = "food"
    TRAVEL = "travel"
    ACCOMODATION = "accomodation"
    OTHER = "other"
