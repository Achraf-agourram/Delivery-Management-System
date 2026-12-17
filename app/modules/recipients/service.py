from sqlalchemy.orm import Session

from app.common.service import BaseService
from app.core.exceptions import BusinessRuleError
from app.modules.recipients.models import Recipient
from app.modules.recipients.repository import RecipientRepository


class RecipientService(BaseService[Recipient]):

    def __init__(self, db: Session):
        super().__init__(
            db,
            RecipientRepository(db)
        )

    def delete(self, recipient_id: int) -> None:
        recipient = self.get(recipient_id)

        if recipient.parcels:
            raise BusinessRuleError(
                "Cannot delete a recipient with associated parcels"
            )

        super().delete(recipient_id)

    def search(self, keyword: str, skip: int = 0, limit: int = 20):
        return self.repository.search(keyword, skip, limit)