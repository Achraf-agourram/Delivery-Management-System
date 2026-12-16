from enum import Enum


class ParcelStatus(str, Enum):
    CREATED = "created"
    COLLECTED = "collected"
    IN_STORAGE = "in_storage"
    IN_TRANSIT = "in_transit"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"


class ParcelPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"