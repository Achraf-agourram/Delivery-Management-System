from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    DateTime,
    Enum as SQLAlchemyEnum,
    ForeignKey,
    Integer,
    String,
    Text,
    func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.modules.parcels.enums import ParcelStatus


class TrackingEvent(Base):
    __tablename__ = "tracking_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    status: Mapped[ParcelStatus] = mapped_column(
        SQLAlchemyEnum(
            ParcelStatus,
            name="tracking_status_values",
            native_enum=False,
            create_constraint=True,
            values_callable=lambda enum: [item.value for item in enum]
        ),
        nullable=False
    )

    changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    comment: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    parcel_id: Mapped[int] = mapped_column(
        ForeignKey("parcels.id", ondelete="CASCADE"),
        nullable=False
    )

    parcel: Mapped["Parcel"] = relationship(
        back_populates="tracking_history"
    )