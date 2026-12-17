from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.common.repository import BaseRepository
from app.modules.recipients.models import Recipient


class RecipientRepository(BaseRepository[Recipient]):

    def __init__(self, db: Session):
        super().__init__(db, Recipient)

    def search(
        self,
        keyword: str,
        skip: int = 0,
        limit: int = 20
    ) -> tuple[list[Recipient], int]:

        pattern = f"%{keyword.strip()}%"

        statement = select(Recipient).where(
            or_(
                Recipient.first_name.ilike(pattern),
                Recipient.last_name.ilike(pattern),
                Recipient.email.ilike(pattern),
                Recipient.phone.ilike(pattern)
            )
        )

        return self.paginate(
            statement,
            skip,
            limit,
            order_by=Recipient.last_name
        )