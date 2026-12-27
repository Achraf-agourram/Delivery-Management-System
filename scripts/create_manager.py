from getpass import getpass

from app.db.session import SessionLocal
from app.core.security import hash_password
from app.modules.auth.enums import UserRole
from app.modules.auth.models import User
from app.modules.auth.repository import UserRepository


def main():

    email = input("Manager email: ").strip().lower()
    password = getpass("Manager password: ")

    if len(password) < 8:
        print("Password must contain at least 8 characters.")
        return

    with SessionLocal() as db:

        users = UserRepository(db)

        if users.get_by_email(email):
            print("This email is already registered.")
            return

        manager = User(
            email=email,
            hashed_password=hash_password(password),
            role=UserRole.GESTIONNAIRE,
            is_active=True
        )

        try:
            db.add(manager)
            db.commit()

            print("Manager account created successfully.")

        except Exception:
            db.rollback()
            raise


if __name__ == "__main__":
    main()