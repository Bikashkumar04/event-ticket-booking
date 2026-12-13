from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


class Base(DeclarativeBase):
    pass


def make_session_factory(url: str):
    return sessionmaker(create_engine(url, pool_pre_ping=True), expire_on_commit=False)
