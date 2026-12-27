from sqlalchemy import select
from sqlalchemy.orm import Session

from app.common.repository import BaseRepository
from app.modules.auth.models import User


class UserRepository(BaseRepository[User]):

    def __init__(self, db: Session):
        super().__init__(db, User)

    def get_by_email(self, email: str) -> User | None:
        statement = select(User).where(
            User.email == email
        )

        return self.db.scalars(statement).first()