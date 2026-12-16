from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum as SQLAlchemyEnum,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.modules.parcels.enums import ParcelStatus, ParcelPriority


class Parcel(Base):
    __tablename__ = "parcels"

    __table_args__ = (
        CheckConstraint("weight > 0", name="positive_weight"),
        CheckConstraint(
            "status != 'delivered' OR proof_of_delivery_path IS NOT NULL",
            name="delivered_requires_proof"
        ),
        Index("ix_parcels_zone_status", "zone_id", "status"),
        Index("ix_parcels_status_priority", "status", "priority"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    tracking_number: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        index=True
    )

    description: Mapped[str] = mapped_column(Text, nullable=False)

    weight: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    status: Mapped[ParcelStatus] = mapped_column(
        SQLAlchemyEnum(
            ParcelStatus,
            name="parcel_status_values",
            native_enum=False,
            create_constraint=True,
            values_callable=lambda enum: [item.value for item in enum]
        ),
        nullable=False,
        default=ParcelStatus.CREATED
    )

    priority: Mapped[ParcelPriority] = mapped_column(
        SQLAlchemyEnum(
            ParcelPriority,
            name="parcel_priority_values",
            native_enum=False,
            create_constraint=True,
            values_callable=lambda enum: [item.value for item in enum]
        ),
        nullable=False,
        default=ParcelPriority.MEDIUM
    )

    destination_city: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    proof_of_delivery_path: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    sender_id: Mapped[int] = mapped_column(
        ForeignKey("clients.id", ondelete="RESTRICT"),
        nullable=False
    )

    recipient_id: Mapped[int] = mapped_column(
        ForeignKey("recipients.id", ondelete="RESTRICT"),
        nullable=False
    )

    courier_id: Mapped[int | None] = mapped_column(
        ForeignKey("couriers.id", ondelete="SET NULL"),
        nullable=True
    )

    zone_id: Mapped[int] = mapped_column(
        ForeignKey("zones.id", ondelete="RESTRICT"),
        nullable=False
    )

    sender: Mapped["Client"] = relationship(
        back_populates="parcels"
    )

    recipient: Mapped["Recipient"] = relationship(
        back_populates="parcels"
    )

    courier: Mapped["Courier | None"] = relationship(
        back_populates="assigned_parcels"
    )

    zone: Mapped["Zone"] = relationship(
        back_populates="parcels"
    )

    tracking_history: Mapped[list["TrackingEvent"]] = relationship(
        back_populates="parcel",
        cascade="all, delete-orphan",
        order_by="TrackingEvent.changed_at"
    )