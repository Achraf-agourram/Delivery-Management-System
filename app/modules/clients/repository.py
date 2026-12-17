from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.common.repository import BaseRepository
from app.modules.clients.models import Client


class ClientRepository(BaseRepository[Client]):

    def __init__(self, db: Session):
        super().__init__(db, Client)

    def search(
        self,
        keyword: str,
        skip: int = 0,
        limit: int = 20
    ) -> tuple[list[Client], int]:

        pattern = f"%{keyword.strip()}%"

        statement = select(Client).where(
            or_(
                Client.first_name.ilike(pattern),
                Client.last_name.ilike(pattern),
                Client.email.ilike(pattern),
                Client.phone.ilike(pattern)
            )
        )

        return self.paginate(
            statement,
            skip,
            limit,
            order_by=Client.last_name
        )