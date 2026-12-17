from sqlalchemy.orm import Session

from app.common.service import BaseService
from app.core.exceptions import BusinessRuleError
from app.modules.clients.models import Client
from app.modules.clients.repository import ClientRepository


class ClientService(BaseService[Client]):

    def __init__(self, db: Session):
        super().__init__(
            db,
            ClientRepository(db)
        )

    def delete(self, client_id: int) -> None:
        client = self.get(client_id)

        if client.parcels:
            raise BusinessRuleError(
                "Cannot delete a client who has associated parcels"
            )

        super().delete(client_id)

    def search(self, keyword: str, skip: int = 0, limit: int = 20):
        return self.repository.search(keyword, skip, limit)
    