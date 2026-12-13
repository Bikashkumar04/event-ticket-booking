import argparse
from getpass import getpass

from pydantic import ValidationError

from app.core.config import Settings
from app.db.session import make_session_factory
from app.schemas.auth import Registration
from app.services.auth import DuplicateEmail, create_user


def main():
    parser = argparse.ArgumentParser(description="Create an event administrator")
    parser.add_argument("--name", required=True)
    parser.add_argument("--email", required=True)
    args = parser.parse_args()
    password = getpass("Password: ")
    if password != getpass("Confirm password: "):
        parser.error("Passwords do not match")
    try:
        payload = Registration(name=args.name, email=args.email, password=password)
    except ValidationError as error:
        parser.error("; ".join(item["msg"] for item in error.errors()))
    with make_session_factory(Settings().database_url)() as db:
        try:
            create_user(db, payload, role="admin")
        except DuplicateEmail:
            parser.error("This email already has an account")
    print("Administrator created.")


if __name__ == "__main__":
    main()
