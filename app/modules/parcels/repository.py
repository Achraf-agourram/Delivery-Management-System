from sqlalchemy import case, func, or_, select
from sqlalchemy.orm import Session

from app.common.repository import BaseRepository
from app.modules.parcels.models import Parcel
from app.modules.parcels.enums import ParcelStatus, ParcelPriority


class ParcelRepository(BaseRepository[Parcel]):

    def __init__(self, db: Session):
        super().__init__(db, Parcel)

    def get_by_tracking_number(
        self,
        tracking_number: str
    ) -> Parcel | None:

        statement = select(Parcel).where(
            Parcel.tracking_number == tracking_number
        )

        return self.db.scalars(statement).first()

    def get_filtered(
        self,
        status: ParcelStatus | None = None,
        zone_id: int | None = None,
        destination_city: str | None = None,
        priority: ParcelPriority | None = None,
        keyword: str | None = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        sender_id: int | None = None,
        courier_id: int | None = None,
        skip: int = 0,
        limit: int = 20
    ) -> tuple[list[Parcel], int]:

        statement = select(Parcel)

        if status is not None:
            statement = statement.where(Parcel.status == status)

        if zone_id is not None:
            statement = statement.where(Parcel.zone_id == zone_id)

        if destination_city:
            statement = statement.where(
                Parcel.destination_city.ilike(
                    f"%{destination_city.strip()}%"
                )
            )

        if priority is not None:
            statement = statement.where(Parcel.priority == priority)

        if sender_id is not None:
            statement = statement.where(
                Parcel.sender_id == sender_id
            )

        if courier_id is not None:
            statement = statement.where(
                Parcel.courier_id == courier_id
            )

        if keyword:
            pattern = f"%{keyword.strip()}%"

            statement = statement.where(
                or_(
                    Parcel.tracking_number.ilike(pattern),
                    Parcel.description.ilike(pattern),
                    Parcel.destination_city.ilike(pattern)
                )
            )

        total_statement = select(func.count()).select_from(
            statement.order_by(None).subquery()
        )

        total = self.db.scalar(total_statement) or 0

        sort_columns = {
            "created_at": Parcel.created_at,
            "tracking_number": Parcel.tracking_number,
            "weight": Parcel.weight,
            "status": Parcel.status,
            "destination_city": Parcel.destination_city
        }

        if sort_by == "priority":
            sort_column = case(
                (Parcel.priority == ParcelPriority.URGENT, 1),
                (Parcel.priority == ParcelPriority.HIGH, 2),
                (Parcel.priority == ParcelPriority.MEDIUM, 3),
                (Parcel.priority == ParcelPriority.LOW, 4),
                else_=5
            )
        else:
            sort_column = sort_columns.get(sort_by)

        if sort_column is None:
            raise ValueError("Unsupported sorting field")

        if sort_order == "asc":
            sort_column = sort_column.asc()
        elif sort_order == "desc":
            sort_column = sort_column.desc()
        else:
            raise ValueError("Sort order must be asc or desc")

        statement = (
            statement
            .order_by(sort_column, Parcel.id.asc())
            .offset(skip)
            .limit(limit)
        )

        parcels = self.db.scalars(statement).all()

        return list(parcels), total