from enum import StrEnum


class PetStatus(StrEnum):
    AVAILABLE = "available"
    PENDING = "pending"
    SOLD = "sold"


class OrderStatus(StrEnum):
    PLACED = "placed"
    APPROVED = "approved"
    DELIVERED = "delivered"
