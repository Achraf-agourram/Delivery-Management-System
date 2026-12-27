from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import (
    ConflictError,
    ForbiddenError,
    UnauthorizedError
)

from app.core.config import settings
from app.core.security import (
    create_access_token,
    hash_password,
    verify_password
)

from app.modules.auth.enums import UserRole
from app.modules.auth.models import User
from app.modules.auth.repository import UserRepository
from app.modules.auth.schemas import RegisterRequest, TokenResponse

from app.modules.clients.models import Client
from app.core.security import password_hash

DUMMY_PASSWORD_HASH = password_hash.hash("dummy-password-for-timing")

class AuthService:

    def __init__(self, db: Session):
        self.db = db
        self.users = UserRepository(db)

    def register(self, payload: RegisterRequest) -> User:

        email = str(payload.email).strip().lower()

        if self.users.get_by_email(email):
            raise ConflictError("Email is already registered")

        try:
            user = User(
                email=email,
                hashed_password=hash_password(payload.password),
                role=UserRole.CLIENT_EXPEDITEUR,
                is_active=True
            )

            self.db.add(user)
            self.db.flush()

            client = Client(
                first_name=payload.first_name,
                last_name=payload.last_name,
                email=email,
                phone=payload.phone,
                address=payload.address,
                user_id=user.id
            )

            self.db.add(client)

            self.db.commit()
            self.db.refresh(user)

            return user

        except IntegrityError as error:
            self.db.rollback()

            raise ConflictError(
                "Unable to register user. Email may already exist."
            ) from error

        except Exception:
            self.db.rollback()
            raise

    def login(
        self,
        email: str,
        password: str
    ) -> TokenResponse:

        email = email.strip().lower()

        user = self.users.get_by_email(email)

        hashed_password = (
            user.hashed_password if user else DUMMY_PASSWORD_HASH
        )

        password_valid = verify_password(password, hashed_password)

        if user is None or not password_valid:
            raise UnauthorizedError("Invalid email or password")

        if not user.is_active:
            raise ForbiddenError("User account is inactive")

        access_token = create_access_token(
            user_id=user.id,
            role=user.role
        )

        return TokenResponse(
            access_token=access_token,
            expires_in=settings.access_token_expire_minutes * 60
        )

    @property
    def _dummy_hash(self) -> str:
        return hash_password("dummy-password-for-timing")