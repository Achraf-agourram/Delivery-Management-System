from __future__ import annotations

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Courier(Base):
    __tablename__ = "couriers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    phone: Mapped[str] = mapped_column(String(30), nullable=False)
    vehicle: Mapped[str] = mapped_column(String(100), nullable=False)

    zone_id: Mapped[int] = mapped_column(
        ForeignKey("zones.id", ondelete="RESTRICT"),
        nullable=False
    )

    zone: Mapped["Zone"] = relationship(
        back_populates="couriers"
    )

    assigned_parcels: Mapped[list["Parcel"]] = relationship(
        back_populates="courier"
    )