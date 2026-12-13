from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models.user import User
from app.schemas.auth import Credentials, Registration

# Perform a bcrypt check even when the account does not exist.
DUMMY_HASH = hash_password("unused-placeholder-password")


class DuplicateEmail(Exception):
    pass


def create_user(db: Session, payload: Registration, *, role: str = "user") -> User:
    user = User(
        name=payload.name, email=payload.email.lower(),
        password_hash=hash_password(payload.password), role=role,
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        if getattr(error.orig.diag, "constraint_name", None) == "uq_users_email":
            raise DuplicateEmail from error
        raise
    return user


def authenticate(db: Session, payload: Credentials) -> User | None:
    user = db.scalar(select(User).where(User.email == payload.email.lower()))
    valid = verify_password(payload.password, user.password_hash if user else DUMMY_HASH)
    return user if valid else None
